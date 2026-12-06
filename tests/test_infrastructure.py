"""Tests for configuration, handoff safety guards and artifact integrity."""
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import artifact
import bootstrap
import check_repo
import config

ROOT = Path(__file__).resolve().parents[1]


class ConfigTests(unittest.TestCase):
    def test_layer_precedence_and_environment_override(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            shutil.copytree(ROOT / "configs", root / "configs",
                            ignore=shutil.ignore_patterns("local"))
            (root / "configs/local").mkdir()
            (root / "configs/local/macos.toml").write_text(
                '[paths]\ndata_dir = "local-data"\nmodel_dir = "local-model"\n',
                encoding="utf-8")
            result = config.load_config("macos", root, {
                "SPACELENS_DATA_DIR": "env-data"})
            self.assertEqual(result["paths"]["data_dir"], "env-data")
            self.assertEqual(result["paths"]["model_dir"], "local-model")
            self.assertEqual(result["paths"]["artifact_dir"], "artifacts")
            self.assertEqual(result["runtime"]["profile"], "macos")

    def test_invalid_profile_and_blank_paths_rejected(self):
        with self.assertRaises(ValueError):
            config.load_config("../secrets", environ={})
        with self.assertRaises(ValueError):
            config.load_config("shared", environ={"SPACELENS_DATA_DIR": ""})

    def test_bootstrap_preserves_local_config_and_env(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            shutil.copytree(ROOT / "configs", root / "configs",
                            ignore=shutil.ignore_patterns("local"))
            shutil.copyfile(ROOT / ".env.example", root / ".env.example")
            with patch.object(bootstrap, "ROOT", root), patch.object(
                    sys, "argv", ["bootstrap.py", "--profile", "macos"]), redirect_stdout(io.StringIO()):
                bootstrap.main()
                local = root / "configs/local/macos.toml"
                local.write_text('# keep local edit\n', encoding="utf-8")
                (root / ".env").write_text('# keep environment\n', encoding="utf-8")
                bootstrap.main()
            self.assertEqual(local.read_text(encoding="utf-8"), '# keep local edit\n')
            self.assertEqual((root / ".env").read_text(encoding="utf-8"), '# keep environment\n')
            self.assertTrue((root / ".venv-tools/pyvenv.cfg").exists())


class ArtifactTests(unittest.TestCase):
    def manifest(self, payload):
        return dict(schema_version=1, artifact_id="test-v1", kind="dataset",
                    version="v1", uri="https://storage.example.invalid/test-v1",
                    source_commit="a" * 40, license="test-only",
                    **artifact.digest(payload))

    def test_checksum_roundtrip_and_tamper_detection(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "payload"
            path.write_bytes(b"synthetic infrastructure test only")
            manifest = self.manifest(path)
            artifact.verify(manifest, path)
            path.write_bytes(b"modified")
            with self.assertRaises(ValueError):
                artifact.verify(manifest, path)

    def test_signed_urls_and_template_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "payload"
            path.write_bytes(b"")
            manifest = self.manifest(path)
            manifest["uri"] += "?signature=do-not-store"
            with self.assertRaises(ValueError):
                artifact.validate_manifest(manifest)
            template = json.loads((ROOT / "manifests/example.artifact.json").read_text(encoding="utf-8"))
            with self.assertRaises(ValueError):
                artifact.verify(template, path)

    def test_malformed_manifest_rejected(self):
        for value in ([], {}, {"schema_version": 2}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                artifact.validate_manifest(value)


class GuardTests(unittest.TestCase):
    def test_secret_detection_does_not_echo_value(self):
        secret = ("gh" + "p_" + "a" * 36).encode()
        errors = check_repo.file_errors("notes.md", secret + b"\n")
        self.assertTrue(any("secret" in error for error in errors))
        self.assertNotIn(secret.decode(), str(errors))

    def test_local_payloads_and_windows_names_rejected(self):
        for name in ("models/test.pt", "data/room.jpg", ".env.production",
                     "configs/local/macos.toml", "notes/CON.txt", "notes/Bad:name.md",
                     "google-services.json"):
            with self.subTest(name=name):
                self.assertTrue(check_repo.file_errors(name, b"sample\n"))
        for name in (".env.example", "configs/macos.example.toml", "data/README.md",
                     "apps/mobile/package-lock.json"):
            with self.subTest(name=name):
                self.assertFalse(check_repo.file_errors(name, b"sample\n"))

    def test_oversized_file_rejected(self):
        with patch.object(check_repo, "MAX_BYTES", 8):
            self.assertTrue(check_repo.file_errors("notes.md", b"12345678\n"))

    def test_crlf_and_bom_rejected(self):
        self.assertTrue(check_repo.file_errors("notes.md", b"text\r\n"))
        self.assertTrue(check_repo.file_errors("notes.md", b"\xef\xbb\xbftext\n"))
        self.assertTrue(check_repo.file_errors("notes.md", b"text\n\n"))
        self.assertTrue(check_repo.file_errors("notes.md", b"text \n"))

    def test_staged_guard_reads_index_not_clean_working_copy(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)

            def git(*args):
                # Trust only this test-created temporary checkout. Some Windows
                # sandbox identities differ from the temporary directory owner.
                return subprocess.check_output(
                    ["git", "-c", f"safe.directory={root.as_posix()}", *args], cwd=root)

            git("init", "-b", "main")
            git("config", "core.autocrlf", "false")
            for name in check_repo.REQUIRED:
                (root / name).write_text("placeholder\n", encoding="utf-8", newline="\n")
            secret = "gh" + "p_" + "a" * 36
            (root / "notes.md").write_text(secret + "\n", encoding="utf-8", newline="\n")
            git("add", ".")
            (root / "notes.md").write_text("clean working copy\n", encoding="utf-8", newline="\n")
            output = io.StringIO()
            with patch.object(check_repo, "ROOT", root), patch.object(check_repo, "git", git), patch.object(
                    sys, "argv", ["check_repo.py", "--staged"]), redirect_stdout(output):
                result = check_repo.main()
            self.assertEqual(result, 1)
            self.assertIn("potential secret", output.getvalue())
            self.assertNotIn(secret, output.getvalue())


if __name__ == "__main__":
    unittest.main()
