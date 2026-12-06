# Artifact metadata

`example.artifact.json` is a template, not an uploaded artifact. Verification
deliberately rejects templates. Each real immutable object gets a unique JSON
manifest containing schema_version, artifact_id, kind, version, credential-free
URI, size_bytes, SHA-256, full source_commit and reviewed license. Add parent
artifact IDs, dataset split, protocol and environment references as applicable.

For a dataset bundle, hash the exact uploaded archive, not a different extracted
tree. For multi-object datasets use a hashed index listing individual objects
and their checksums, referenced by a top-level manifest. Do not store user room
details, credentials or expiring signed URLs. See `docs/ARTIFACTS.md`.
