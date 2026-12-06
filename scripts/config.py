"""Explicit, standard-library configuration for infrastructure tools only."""
import os
from pathlib import Path
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
PATH_OVERRIDES = {
    "SPACELENS_DATA_DIR": "data_dir",
    "SPACELENS_MODEL_DIR": "model_dir",
    "SPACELENS_ARTIFACT_DIR": "artifact_dir",
}


def native_profile():
    if sys.platform == "win32":
        return "windows"
    if sys.platform == "darwin":
        return "macos"
    return "shared"


def selected_profile(profile=None, environ=None):
    env = os.environ if environ is None else environ
    value = profile or env.get("SPACELENS_PROFILE") or native_profile()
    if value not in {"windows", "macos", "shared"}:
        raise ValueError("Profile must be windows, macos or shared")
    return value


def load_config(profile=None, root=ROOT, environ=None):
    env = os.environ if environ is None else environ
    profile = selected_profile(profile, env)
    sources = [root / "configs/base.toml"]
    if profile != "shared":
        sources.append(root / f"configs/{profile}.example.toml")
    sources.append(root / f"configs/local/{profile}.toml")
    result = {}
    for source in sources:
        if not source.exists():
            if source == sources[0]:
                raise ValueError("Missing configs/base.toml")
            continue
        with source.open("rb") as stream:
            values = tomllib.load(stream)
        for section, content in values.items():
            if not isinstance(content, dict):
                raise ValueError("Config must contain TOML tables")
            result.setdefault(section, {}).update(content)
    result.setdefault("runtime", {})["profile"] = profile
    for variable, key in PATH_OVERRIDES.items():
        if variable in env:
            result.setdefault("paths", {})[key] = env[variable]
    for key in PATH_OVERRIDES.values():
        value = result.get("paths", {}).get(key)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Missing or invalid paths.{key}")
    return result
