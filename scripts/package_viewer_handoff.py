"""Create a local, checksummed viewer bundle without weights or raw datasets."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

FILES = ["scene.glb", "camera.json", "room.json", "metrics.json",
         "reconstruction_metadata.json", "input_rgb.png", "depth_preview.png"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reconstruction", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Refusing to overwrite an existing viewer bundle")
    contents = {name: (args.reconstruction / name).read_bytes() for name in FILES}
    index = {"schema_version": "spacelens-viewer-bundle/1.0.0",
             "storage_status": "local_only_not_uploaded",
             "files": [{"name": name, "size_bytes": len(payload),
                        "sha256": hashlib.sha256(payload).hexdigest()}
                       for name, payload in contents.items()]}
    readme = ("SpaceLens Phase 1 partial visible-surface estimate.\n"
              "Read camera.json and room.json before importing scene.glb.\n"
              "GLB is right-handed glTF, meters, camera origin; Unity importer conversions vary.\n"
              "Room dimensions are null; wall planes are unverified geometric candidates.\n"
              "Scale is model-predicted, uncalibrated. This is not a complete room.\n"
              "Official sample provenance: manifests/moge-houseindoor.json in the source repo.\n"
              "Do not redistribute the photo as a dataset; separate photo attribution is not supplied upstream.\n")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(args.output, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, payload in contents.items():
            archive.writestr(name, payload)
        archive.writestr("SHA256.json", json.dumps(index, indent=2) + "\n")
        archive.writestr("README.txt", readme)
    with zipfile.ZipFile(args.output) as archive:
        if archive.testzip() is not None:
            raise ValueError("Archive CRC validation failed")
        for record in index["files"]:
            if hashlib.sha256(archive.read(record["name"])).hexdigest() != record["sha256"]:
                raise ValueError("Archive checksum roundtrip failed")
    index["archive"] = {"name": args.output.name, "size_bytes": args.output.stat().st_size,
                        "sha256": hashlib.sha256(args.output.read_bytes()).hexdigest()}
    args.output.with_suffix(".manifest.json").write_text(json.dumps(index, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(index["archive"], indent=2))


if __name__ == "__main__":
    main()
