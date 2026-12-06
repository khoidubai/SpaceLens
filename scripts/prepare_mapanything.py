"""Fetch pinned official MapAnything weights and genuine paired indoor demo images."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
SPACE_REVISION = "f6518e41a09882228e94436c60a87df7711ce155"


def digest(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def download(url, path, expected=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        partial = path.with_suffix(path.suffix + ".part")
        print("Downloading", path.name, flush=True)
        if sys.platform == "win32":
            subprocess.run(["curl.exe", "--silent", "--show-error", "--fail", "--location", "--retry", "3", "--connect-timeout", "20",
                            "--max-time", "3600", "--continue-at", "-", "--output", str(partial),
                            url + "?download=true"], check=True)
        else:
            with urllib.request.urlopen(url + "?download=true", timeout=120) as response, partial.open("wb") as output:
                shutil.copyfileobj(response, output, length=1024 * 1024)
        if expected and digest(partial) != expected:
            raise ValueError("Official SHA-256 mismatch: " + path.name)
        partial.replace(path)
    if expected and digest(path) != expected:
        raise ValueError("Existing file fails official SHA-256: " + path.name)


def main():
    config = json.loads((ROOT / "configs/mapanything.json").read_text())
    target = ROOT / config["checkpoint_local"]
    prefix = f"https://huggingface.co/{config['model_repository']}/resolve/{config['model_revision']}/"
    download(prefix + "config.json", target / "config.json")
    download(prefix + "model.safetensors", target / "model.safetensors", config["checkpoint_sha256"])
    manifest = {"schema_version": 1, "artifact_id": "mapanything-apache-v1-official", "kind": "model",
                "version": config["model_revision"], "uri": prefix + "model.safetensors",
                "source_commit": config["source_revision"], "license": "Apache-2.0",
                "size_bytes": (target / "model.safetensors").stat().st_size,
                "sha256": config["checkpoint_sha256"]}
    (ROOT / "manifests/mapanything-apache-v1.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    url = f"https://huggingface.co/api/spaces/facebook/map-anything/tree/{SPACE_REVISION}/examples/Desk"
    with urllib.request.urlopen(url, timeout=60) as response:
        entries = json.load(response)
    files = []
    for index, item in enumerate(entry for entry in entries if entry["type"] == "file"):
        source = f"https://huggingface.co/spaces/facebook/map-anything/resolve/{SPACE_REVISION}/{item['path']}"
        path = ROOT / f"data/test-cases/official-desk/inputs/view-{index:02d}.jpg"
        expected = item.get("lfs", {}).get("oid")
        download(source, path, expected)
        files.append({"path": path.relative_to(ROOT).as_posix(), "source": source,
                      "sha256": digest(path), "size_bytes": path.stat().st_size})
    sample = {"schema_version": "spacelens-test-case/1.0.0", "id": "official-desk",
              "name": "Official MapAnything Desk · paired indoor views", "same_scene": True,
              "source": "official facebook/map-anything demo", "source_revision": SPACE_REVISION,
              "image_license": "Not separately stated for demo photographs; local research use, no redistribution claim",
              "ground_truth": None, "files": files}
    (ROOT / "manifests/official-desk-case.json").write_text(json.dumps(sample, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("Verified model and", len(files), "genuine indoor views", flush=True)


if __name__ == "__main__":
    main()
