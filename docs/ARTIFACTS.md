# Data, weights and experiment synchronization

Git contains source code, committed nonsecret config, locks, tiny sanitized run
summaries and artifact metadata. Root `data/`, `models/`, `artifacts/` are local
caches; their payloads are ignored. Avoid syncing a live working tree through
OneDrive/iCloud/Dropbox: Git manages source and immutable object storage manages
payloads. Do not copy environments or overwrite a shared `latest` checkpoint.

## Proposed storage approach

Select private object storage (for example S3-compatible storage) or an
access-controlled lab server in ARTIFACT-001. Agree identity/access, encryption,
retention, costs and raw-capture privacy before provisioning. Use separate
credentials for each machine stored outside the repo. Upload objects under
immutable dataset/model/run IDs; publish metadata only after successful upload
and independent download verification. Enable object versioning where available.

DVC is a candidate for dataset/model versioning with an external remote; it is
not installed or configured yet. If selected, commit `.dvc` pointers, `dvc.yaml`
and `dvc.lock`, keep remote credentials in local config, and document `dvc pull`
and `dvc push` on both OSes. A candidate tracker such as MLflow may later record
run metrics/parameters with a private artifact store. Its DB and full logs must
not be committed. The initial vendor-neutral manifest workflow works without
either tool. Git LFS is an optional future choice for a limited curated binary
set after reviewing quotas; it is not the default dataset/checkpoint store.

## Producer workflow

1. Start from a known clean source commit. Record hardware, dependency locks,
   configuration hash, seed, protocol, inputs and license/consent constraints.
2. Write results to `artifacts/<unique-run-id>/`; weights to versioned local
   `models/` paths; datasets to versioned `data/` paths. Never commit payloads.
3. Compute `python scripts/artifact.py hash <local-file>`. This reads bytes only,
   and outputs size and SHA-256; it does not deserialize a checkpoint.
4. Upload using the chosen storage provider's authenticated tool. No provider
   endpoint or upload is configured by this bootstrap. Verify the uploaded
   object through a separate download and hash comparison.
5. Copy the manifest template, replace every placeholder with real metadata,
   remove `template_only`, and use a credential-free immutable object URI.
   The source_commit is the code used to produce the artifact, not the future
   metadata commit. For multi-file data use the index scheme in manifests/README.
6. Run `python scripts/artifact.py verify <manifest.json> <downloaded-file>`.
   Commit the manifest and small experiment summary. Record successful upload,
   checksum round trip and access scope in the handoff, then push the branch.

## Consumer workflow

1. Fetch the handoff commit and referenced manifests.
2. Authenticate locally and download each required object with the storage tool
   into an ignored cache. Confirm license/consent and access permissions first.
3. Verify size and checksum using the same verify command. A failure blocks use;
   do not silently fall back to another version or execute untrusted model files.
4. Recreate the correct OS/component environment, use the recorded config, then
   run the documented evaluation. macOS may consume a later mobile export rather
   than CUDA training weights, but export format/model selection awaits survey.

Experiment summaries use `docs/templates/EXPERIMENT.md`, including failed runs,
source commit, input/output artifact IDs, locks, hardware and exact commands.
No real data, checkpoint or experimental result has been synced yet.

Official references: [DVC remote storage](https://doc.dvc.org/user-guide/data-management/remote-storage),
[GitHub large files](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github).
