"""Fetch only pinned official source/checkpoint/sample; no framework install."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import urllib.request

ROOT = Path(__file__).resolve().parents[1]


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    config = json.loads((ROOT / "configs/moge2.json").read_text(encoding="utf-8"))
    source = ROOT / ".cache/vendor/MoGe"
    if not source.exists():
        source.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "--no-checkout", "--filter=blob:none",
                        config["source_repository"], str(source)], check=True)
        subprocess.run(["git", "-C", str(source), "checkout", "--detach",
                        config["source_revision"]], check=True)
    revision = subprocess.check_output(["git", "-C", str(source), "rev-parse", "HEAD"], text=True).strip()
    if revision != config["source_revision"]:
        raise ValueError("Existing vendor checkout differs from configured source; inspect without discarding it")
    repository, model_revision = config["model_repository"], config["model_revision"]
    request = urllib.request.Request(
        f"https://huggingface.co/api/models/{repository}/revision/{model_revision}?blobs=true",
        headers={"User-Agent": "SpaceLens-research"})
    with urllib.request.urlopen(request, timeout=60) as response:
        info = json.load(response)
    entry = next(item for item in info["siblings"] if item["rfilename"] == config["checkpoint_file"])
    expected = entry["lfs"]["sha256"]
    checkpoint = ROOT / config["checkpoint_local"]
    checkpoint.parent.mkdir(parents=True, exist_ok=True)
    url = f"https://huggingface.co/{repository}/resolve/{model_revision}/{config['checkpoint_file']}"
    if not checkpoint.exists():
        partial = checkpoint.with_suffix(".part")
        print("Downloading pinned official checkpoint", flush=True)
        with urllib.request.urlopen(url, timeout=60) as response, partial.open("wb") as output:
            shutil.copyfileobj(response, output, length=1024 * 1024)
        if sha256(partial) != expected:
            raise ValueError("Downloaded checkpoint does not match official LFS SHA-256")
        partial.replace(checkpoint)
    if sha256(checkpoint) != expected:
        raise ValueError("Existing checkpoint fails official SHA-256; inspect it manually")
    sample_name = "01_HouseIndoor.jpg"
    sample = ROOT / "data/samples" / sample_name
    sample.parent.mkdir(parents=True, exist_ok=True)
    if not sample.exists():
        shutil.copyfile(source / "example_images" / sample_name, sample)
    if sha256(sample) != sha256(source / "example_images" / sample_name):
        raise ValueError("Existing local sample differs from pinned official sample")
    common = {"schema_version": 1, "version": model_revision,
              "source_commit": revision, "license": "MIT"}
    model_manifest = dict(common, artifact_id="moge2-vits-normal-official", kind="model",
                          uri=url, sha256=expected, size_bytes=checkpoint.stat().st_size,
                          model_repository=repository, model_revision=model_revision)
    sample_manifest = dict(common, artifact_id="moge-houseindoor-official", kind="dataset",
                           version=revision,
                           uri=f"https://raw.githubusercontent.com/microsoft/MoGe/{revision}/example_images/{sample_name}",
                           sha256=sha256(sample), size_bytes=sample.stat().st_size,
                           license_note="Official repository sample distributed with MIT LICENSE; no image-specific attribution supplied. Do not assert independent photo rights or redistribute as a dataset.")
    for name, value in [("moge2-vits-normal.json", model_manifest), ("moge-houseindoor.json", sample_manifest)]:
        (ROOT / "manifests" / name).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Verified checkpoint: {checkpoint.stat().st_size} bytes / {expected}")
    print("Verified official indoor sample; payloads remain ignored")


if __name__ == "__main__":
    main()
