"""Idempotent, offline infrastructure setup. No runtime/framework installation."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import venv

from config import ROOT, selected_profile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=["windows", "macos", "shared"])
    parser.add_argument("--configure-git", action="store_true",
                        help="Set local line endings, ff-only pulls and hooks")
    args = parser.parse_args()
    if sys.version_info[:2] != (3, 12):
        parser.error("Use Python 3.12 for infrastructure tools")
    profile = selected_profile(args.profile)
    target = ROOT / ".venv-tools"
    if not target.exists():
        venv.EnvBuilder(with_pip=False).create(target)
        print("Created .venv-tools (standard library only, no pip)")
    else:
        print("Preserved existing .venv-tools")
    source = ROOT / (f"configs/{profile}.example.toml"
                     if profile != "shared" else "configs/base.toml")
    local = ROOT / f"configs/local/{profile}.toml"
    local.parent.mkdir(parents=True, exist_ok=True)
    if not local.exists():
        shutil.copyfile(source, local)
        print(f"Created configs/local/{profile}.toml")
    dotenv = ROOT / ".env"
    if not dotenv.exists():
        template = (ROOT / ".env.example").read_text(encoding="utf-8")
        dotenv.write_text(template.replace("SPACELENS_PROFILE=windows",
                                          f"SPACELENS_PROFILE={profile}"),
                          encoding="utf-8", newline="\n")
        print("Created .env (not auto-loaded)")
    for name in ("data", "models", "artifacts"):
        (ROOT / name).mkdir(exist_ok=True)
    if args.configure_git:
        for key, value in (("core.autocrlf", "false"), ("core.safecrlf", "true"),
                           ("pull.ff", "only"), ("fetch.prune", "true"),
                           ("core.hooksPath", ".githooks")):
            subprocess.run(["git", "config", "--local", key, value],
                           cwd=ROOT, check=True)
        print("Configured local Git settings and pre-commit hook")
    print("Next: run scripts/doctor.py, scripts/check_repo.py and unittest")


if __name__ == "__main__":
    main()
