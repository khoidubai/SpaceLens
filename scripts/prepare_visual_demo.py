"""Cache pinned Three.js modules locally with npm tarball integrity verification."""
import base64
import hashlib
import io
import json
from pathlib import Path
import tarfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.180.0"
FILES = ["build/three.module.js", "build/three.core.js", "examples/jsm/controls/OrbitControls.js",
         "examples/jsm/loaders/GLTFLoader.js", "examples/jsm/loaders/PLYLoader.js",
         "examples/jsm/utils/BufferGeometryUtils.js", "LICENSE"]
FILES += ["examples/jsm/exporters/GLTFExporter.js"]


def main():
    with urllib.request.urlopen(f"https://registry.npmjs.org/three/{VERSION}", timeout=60) as response:
        metadata = json.load(response)
    with urllib.request.urlopen(metadata["dist"]["tarball"], timeout=60) as response:
        payload = response.read()
    integrity = "sha512-" + base64.b64encode(hashlib.sha512(payload).digest()).decode()
    if integrity != metadata["dist"]["integrity"]:
        raise ValueError("Three.js archive integrity mismatch")
    target = ROOT / ".cache/visual-demo/three"
    records = []
    with tarfile.open(fileobj=io.BytesIO(payload), mode="r:gz") as archive:
        for name in FILES:
            # Extract only explicitly named regular files, never archive paths.
            member = archive.getmember("package/" + name)
            if not member.isfile():
                raise ValueError("Unexpected archive member type")
            data = archive.extractfile(member).read()
            destination = target / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)
            records.append({"file": name, "sha256": hashlib.sha256(data).hexdigest()})
    manifest = {"package": "three", "version": VERSION, "license": "MIT",
                "source": "https://github.com/mrdoob/three.js", "tarball": metadata["dist"]["tarball"],
                "integrity": integrity, "files": records,
                "runtime": "local same-origin assets, no CDN requests"}
    (ROOT / "services/api/visual_demo/frontend-dependencies.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Verified and cached Three.js {VERSION}: {len(records)} files")


if __name__ == "__main__":
    main()
