"""Report infrastructure readiness without revealing config values or secrets."""
import platform
import subprocess
import sys

from config import ROOT, load_config


def main():
    failures = []
    print(f"OS: {platform.system()} {platform.release()} / {platform.machine()}")
    print(f"Python: {platform.python_version()}")
    if sys.version_info[:2] != (3, 12):
        failures.append("Use Python 3.12 for infrastructure")
    try:
        config = load_config()
        print(f"Config profile: {config['runtime']['profile']} (parsed)")
    except (ValueError, OSError):
        failures.append("Config invalid; inspect locally (values suppressed)")
    try:
        result = subprocess.run(["git", "--version"], check=True,
                                capture_output=True, text=True, cwd=ROOT)
        print(result.stdout.strip())
        subprocess.run(["git", "rev-parse", "--git-dir"], check=True,
                       capture_output=True, cwd=ROOT)
    except (OSError, subprocess.CalledProcessError):
        failures.append("Git missing or this is not a Git checkout")
    if not (ROOT / ".venv-tools/pyvenv.cfg").exists():
        failures.append("Run scripts/bootstrap.py to create .venv-tools")
    for error in failures:
        print(f"FAIL: {error}")
    if not failures:
        print("PASS: infrastructure only; no GPU, app, device or remote checks")
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
