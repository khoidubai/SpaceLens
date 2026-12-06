# PHASE1-001 — inspected Windows environment

Inspection date: 2026-12-06, Asia/Taipei. Hardware/tool commands were executed;
these are observations, not minimum system requirements.

| Item | Observed |
| --- | --- |
| OS / architecture | Windows 11 / AMD64 |
| Machine model | Lenovo model 83DG |
| CPU | Intel Core i9-14900HX, 24 cores / 32 logical processors |
| Physical RAM | 34,124,718,080 bytes (31.78 GiB usable inventory) |
| GPU | NVIDIA GeForce RTX 4060 Laptop GPU |
| GPU memory | 8,188 MiB reported by nvidia-smi |
| Driver | 621.14, WDDM |
| Driver CUDA UMD capability | 13.5; this is not an installed toolkit version |
| CUDA toolkit compiler | nvcc not found on PATH |
| Free C: space at inspection | 591,239,929,856 bytes; varies during installation |
| Free D: space at inspection | 208,364,421,120 bytes |
| Python | CPython 3.12.10; only Python312 runtime directory observed |
| Initial global packages | pip 25.0.1 only; global runtime not modified |
| Git | 2.56.1.windows.1 |
| Other commands | cmake/ffmpeg not found on PATH; not needed for this baseline |

Existing repo was clean on main, commit `bc55a57`, with an HTTPS origin at
`https://github.com/khoidubai/SpaceLens.git`. Fetch succeeded; a separate
`feat/windows/phase1-moge2` task branch was created. Existing 48-file scaffold
was preserved; no application/ML runtime or local indoor photo existed in its
tracked contents. Infrastructure doctor passed. No private room capture folders
outside the workspace were searched.

The inference runtime uses `.venv-moge2`, distinct from `.venv-tools` and global
Python. Official PyTorch CUDA 12.8 wheels supply the runtime; no toolkit/driver
installation is needed for wheel inference. Exact installed packages and actual
CUDA availability are recorded after successful setup. macOS, Unity/Xcode,
Android and iPhone deployment are outside this executed environment check.

Commands: `git status --short --branch`, `git log -5 --oneline`, `git remote -v`,
`git fetch --prune origin`, `python scripts/doctor.py`, `python --version`,
`python -m pip list`, `Get-Command`, `nvidia-smi`,
`nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv`,
`Get-CimInstance Win32_ComputerSystem`, `Get-CimInstance Win32_Processor`,
`Get-PSDrive -PSProvider FileSystem`.
