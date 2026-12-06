"""Guard tracked/unignored files, or exact staged blobs with --staged.

This is a lightweight accidental-commit guard, not a complete secret scanner.
Never print matching secrets. Local ignored payloads are intentionally excluded.
"""
import argparse
from pathlib import Path, PurePosixPath
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 5 * 1024 * 1024
RESERVED = re.compile(r"^(con|prn|aux|nul|com[0-9]|lpt[0-9])(?:\.|$)", re.I)
PAYLOAD_SUFFIXES = {
    ".pt", ".pth", ".ckpt", ".safetensors", ".onnx", ".tflite", ".mlmodel",
    ".npy", ".npz", ".pkl", ".h5", ".hdf5", ".parquet", ".ply", ".pcd",
    ".mp4", ".mov", ".zip", ".tar", ".gz", ".7z", ".apk", ".aab", ".ipa",
    ".glb", ".gltf", ".obj", ".stl", ".fbx",
}
SECRET_SUFFIXES = {".pem", ".key", ".p12", ".pfx", ".jks", ".keystore",
                   ".mobileprovision"}
TEXT_SUFFIXES = {".md", ".py", ".json", ".toml", ".yaml", ".yml", ".sh",
                 ".lock", ".example", ".in"}
SECRET_PATTERNS = [
    re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(rb"gh[pousr]_[A-Za-z0-9]{30,}"),
    re.compile(rb"github_pat_[A-Za-z0-9_]{40,}"),
    re.compile(rb"AKIA[0-9A-Z]{16}"),
    re.compile(rb"sk-(?:proj-)?[A-Za-z0-9_-]{32,}"),
]
REQUIRED = {"AGENTS.md", "PROJECT_CONTEXT.md", "PROGRESS.md", "TODO.md",
            "DECISIONS.md", "README.md", ".gitignore", ".gitattributes"}


def file_errors(name, payload):
    path = PurePosixPath(name)
    errors = []
    for part in path.parts:
        if (RESERVED.match(part) or part.endswith((" ", "."))
                or any(c in part for c in '<>:"\\|?*')
                or any(ord(c) < 32 for c in part)):
            errors.append("nonportable filename")
            break
    if path.suffix.lower() in PAYLOAD_SUFFIXES:
        errors.append("binary payload belongs outside Git")
    if path.suffix.lower() in SECRET_SUFFIXES:
        errors.append("credential/signing file forbidden")
    if path.parts[0] in {"data", "models", "artifacts"} and name != f"{path.parts[0]}/README.md":
        errors.append("local cache content forbidden")
    if (path.name.startswith(".env") and path.name != ".env.example"
            or name.startswith("configs/local/") and path.name != ".gitkeep"
            or path.name in {"google-services.json", "GoogleService-Info.plist",
                             "local.properties", "key.properties"}
            or path.name.startswith(("id_rsa", "id_ed25519", "credentials", "service-account"))):
        errors.append("machine-local or credential file forbidden")
    if len(payload) > MAX_BYTES:
        errors.append("file exceeds repository policy of 5 MiB")
    if any(pattern.search(payload) for pattern in SECRET_PATTERNS):
        errors.append("potential secret detected (value suppressed)")
    is_text = path.suffix in TEXT_SUFFIXES or path.name in {
        ".gitignore", ".gitattributes", ".editorconfig", ".python-version", "pre-commit"}
    if is_text:
        try:
            text = payload.decode("utf-8")
            if text.startswith("\ufeff") or "\r" in text:
                errors.append("text must be UTF-8 without BOM and use LF")
            if text and not text.endswith("\n"):
                errors.append("missing final newline")
            if text.endswith("\n\n") or any(line.rstrip(" \t") != line for line in text.splitlines()):
                errors.append("extra EOF blank line or trailing whitespace")
        except UnicodeDecodeError:
            errors.append("text must be UTF-8")
    return errors


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--staged", action="store_true")
    args = parser.parse_args()
    try:
        tracked = set(git("ls-files", "-z").decode("utf-8").split("\0")) - {""}
        if args.staged:
            names = set(git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z")
                        .decode("utf-8").split("\0")) - {""}
        else:
            names = tracked | (set(git("ls-files", "--others", "--exclude-standard", "-z")
                                   .decode("utf-8").split("\0")) - {""})
        failures = []
        all_names = tracked | names
        folded = {}
        for name in sorted(all_names):
            folded_name = name.casefold()
            if folded_name in folded and folded[folded_name] != name:
                failures.append(f"{name}: case collision with {folded[folded_name]}")
            folded[folded_name] = name
        for name in sorted(names):
            entry = git("ls-files", "--stage", "--", name)
            if entry.startswith(b"120000 ") or (ROOT / name).is_symlink():
                failures.append(f"{name}: symlinks are not portable")
                continue
            try:
                size = (int(git("cat-file", "-s", f":{name}")) if args.staged
                        else (ROOT / name).stat().st_size)
                if size > MAX_BYTES:
                    failures.append(f"{name}: file exceeds repository policy of 5 MiB")
                    continue
                payload = git("show", f":{name}") if args.staged else (ROOT / name).read_bytes()
            except (OSError, subprocess.CalledProcessError):
                failures.append(f"{name}: cannot read file")
                continue
            failures.extend(f"{name}: {error}" for error in file_errors(name, payload))
        for name in sorted(REQUIRED):
            present = name in tracked if args.staged else (ROOT / name).is_file()
            if not present:
                failures.append(f"{name}: missing required repository file")
    except (OSError, UnicodeError, subprocess.CalledProcessError):
        print("FAIL: run inside a valid Git checkout with Git available")
        return 1
    for failure in failures:
        print(f"FAIL: {failure}")
    if not failures:
        print(f"PASS: {len(names)} {'staged' if args.staged else 'tracked/unignored'} files checked")
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
