"""Hash or verify a local artifact; never uploads/downloads or loads model code."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit


def digest(path):
    hasher = hashlib.sha256()
    size = 0
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            size += len(block)
            hasher.update(block)
    return {"size_bytes": size, "sha256": hasher.hexdigest()}


def validate_manifest(manifest):
    if not isinstance(manifest, dict):
        raise ValueError("Manifest must be a JSON object")
    if manifest.get("schema_version") != 1:
        raise ValueError("Unsupported schema_version")
    for field in ("artifact_id", "version", "uri", "license", "source_commit"):
        if not isinstance(manifest.get(field), str) or not manifest[field].strip():
            raise ValueError(f"Missing {field}")
    if manifest.get("kind") not in {"dataset", "model", "experiment", "build"}:
        raise ValueError("Invalid artifact kind")
    if (type(manifest.get("size_bytes")) is not int
            or manifest["size_bytes"] < 0):
        raise ValueError("Invalid size_bytes")
    if not re.fullmatch(r"[0-9a-f]{64}", str(manifest.get("sha256", ""))):
        raise ValueError("Invalid SHA-256")
    if not re.fullmatch(r"[0-9a-f]{40}", manifest["source_commit"]):
        raise ValueError("source_commit must be a full Git commit ID")
    uri = urlsplit(manifest["uri"])
    if uri.scheme not in {"s3", "gs", "https", "ssh", "azure"} or not uri.netloc:
        raise ValueError("Use a nonlocal external storage URI")
    if uri.username or uri.password or uri.query or uri.fragment:
        raise ValueError("URI must not contain credentials or signed query parameters")


def verify(manifest, path):
    validate_manifest(manifest)
    if manifest.get("template_only"):
        raise ValueError("Template is not a real artifact manifest")
    actual = digest(path)
    if any(actual[key] != manifest[key] for key in actual):
        raise ValueError("Artifact size or SHA-256 mismatch")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    hash_parser = sub.add_parser("hash")
    hash_parser.add_argument("file", type=Path)
    verify_parser = sub.add_parser("verify")
    verify_parser.add_argument("manifest", type=Path)
    verify_parser.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "hash":
            print(json.dumps(digest(args.file), indent=2))
        else:
            manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
            verify(manifest, args.file)
            print("PASS: artifact size and SHA-256 verified")
    except (OSError, ValueError):
        # Suppress config/file contents, paths and signed URL values.
        print("FAIL: invalid manifest, unreadable file, template, or checksum mismatch")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
