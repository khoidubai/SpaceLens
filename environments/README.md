# Environments and dependency ownership

Owner-authorized Phase 1 profiles now exist: `windows/moge2` preserves the
executed baseline, `windows/visual-demo` extends that environment with local
FastAPI, and `windows/mapanything` owns a separate `.venv-mapanything`. The latter
uses NumPy 2.x and must never be installed into `.venv-moge2`. See docs/MULTIVIEW.md
for source/checkpoint pins, actual execution evidence and setup commands.

`python scripts/bootstrap.py` creates only `.venv-tools` (Python 3.12), copies
the relevant OS config and `.env.example` if missing, and makes local artifact
directories. It never installs an ML or mobile stack. Re-running preserves local
files. Use an installed `python3.12` on macOS if `python` resolves differently.

The `requirements-tools.lock` file is intentionally empty of packages. No
third-party tooling dependencies are needed in this phase. `.python-version`
documents the infrastructure interpreter family; exact Python and OS versions
are captured in handoffs/experiments rather than assumed equal across machines.

After the survey, each runtime gets its own environment and owned dependency
declaration plus complete reproducible lock. Example layout (not created yet):

- `environments/windows/ml/`: approved Python, GPU framework, CUDA/driver and
  native compiler compatibility evidence; GPU lock and install commands.
- `environments/shared/api/`: backend declaration/lock independent from training.
- `apps/mobile/`: selected framework's native dependency declaration and locks;
  retain applicable package manager, CocoaPods, Swift or Gradle wrapper locks.
- `environments/macos/`: approved mobile tool versions and any CPU research tools.

Pin direct and transitive versions and source indexes; use integrity hashes where
supported. Separate GPU/CPU builds and platform-native dependencies. Do not freeze
a developer's unrelated global environment into a shared requirements file.
Document lock generation/install commands, OS/architecture, license and test
evidence in the same PR. One branch owns lock changes; other agents rebase after
merge. Never copy virtualenvs, node_modules, Pods, SDKs or build outputs between OSes.
