# INFRA-001 — SpaceLens cross-platform infrastructure

- Date: 2026-12-06 (Asia/Taipei).
- Status: local task done; publication blocked under REMOTE-001.
- Writer: windows/codex.
- Branch: main (one-time bootstrap exception); base commit: none, empty repository.
- Remote state: not configured; no initial commit because Git identity is absent.
- Resume reference: local files only until the owner commits and pushes. This is
  a prepared handoff record, not a claim that the other machine can fetch it yet.
- Next owner: project-owner for publication, then macos/codex for MAC-001.

## Goal and changes

Prepared the requested monorepo structure, AGENTS.md and four shared memory
files, ADRs, platform config examples, dependency policy, Git workflow,
ignore/attributes/editor rules, offline Python tools, commit guard and CI matrix.
README contains setup and both task-transfer and first-publication instructions.
Artifact policy uses immutable metadata and checksums with external private
payload storage; no storage provider, dataset or model has been selected.
No application feature, backend endpoint, training or reconstruction algorithm
was implemented. Survey acceptance remains the implementation gate.

## Validation

Environment: Windows 11 AMD64; Python 3.12.10; Git 2.56.1.windows.1.

- `python scripts/bootstrap.py --configure-git`: PASS outside the sandbox after
  Git ownership checks blocked the sandbox identity. Local-only Git settings
  configured; no global trust changes. `.venv-tools`, `.env` and local Windows
  TOML created; repeated bootstrap preserves local data.
- `python scripts/doctor.py`: PASS, infrastructure only.
- `python scripts/check_repo.py`: PASS.
- `python -m unittest discover -s tests -v`: PASS, 11 tests. Covers config
  precedence/invalid values, bootstrap idempotence, artifact checksum round trip
  and corruption, malformed/templates/signed URLs, unsafe files/names/line endings,
  size guard, secret redaction and exact staged-content scanning.
- `git diff --check`: PASS. Initial untracked files are additionally checked
  after staging with `git diff --cached --check` before publication.
- `git check-ignore` positive/negative examples: PASS; ignored local caches,
  credentials/config, Python caches, Pods/node_modules; retained examples,
  cache READMEs, package-lock.json and Podfile.lock eligibility.
- Final staged policy/whitespace validation: PASS with scripts/check_repo.py
  --staged and git diff --cached --check. Hook index mode: executable (100755).
  Initial EOF blank-line findings were corrected before the passing check.
- macOS/Linux CI, Xcode/device/Android/GPU checks: NOT RUN.
- External artifact upload/download: NOT RUN. Checksum tests use synthetic bytes.

## Remaining work and blockers

No Git name/email, private remote URL or storage credentials were supplied.
Local files cannot serve as a cross-machine handoff until committed and pushed.
GitHub rules/settings and CI exist as instructions/config only, not observed
remote state. No dependency compatibility/performance results exist yet.

## Resume steps

1. Read AGENTS.md and root memory files, inspect Git status. Preserve these local
   files; the initial repository has no HEAD yet.
2. Follow README first-publication instructions: configure the real Git identity,
   review/stage the intended scaffold, mark the hook executable in the index,
   run staged checks, commit and connect the actual empty private repository.
3. Push main, record its actual commit, activate available branch/CI rules and
   verify remote CI. Update REMOTE-001/context/progress with real evidence.
4. On macOS clone independently, run bootstrap/checks/tests with Python 3.12,
   claim MAC-001 on a new branch and append a new handoff with Mac results.
5. Claim and execute SURVEY-001. Do not choose the ML/mobile/backend stack or
   implement core features until owner acceptance is recorded.
