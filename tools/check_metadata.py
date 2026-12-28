#!/usr/bin/env python3
"""Offline checks for latest.json and models.json.

latest.json must carry a well-formed SHA-256 for every platform download
(LangPlayer only verifies a package when a hash is present, so a missing
hash would silently skip the integrity check). models.json must pin one
Hugging Face revision -- never the mutable main branch -- with an exact
size and SHA-256 per model.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEX64 = re.compile(r"^[0-9a-f]{64}$")
PLATFORMS = ("linux", "windows", "macos")


def check_latest(data):
    errors = []
    version = data.get("version", "")
    if not re.fullmatch(r"\d+\.\d+\.\d+", version or ""):
        errors.append(f"latest.json: bad version {version!r}")
    downloads = data.get("downloads") or {}
    sha256s = data.get("sha256s") or {}
    for platform in PLATFORMS:
        url = downloads.get(platform, "")
        if not url.startswith("https://github.com/profile-palash/langplayer-plugin-whisper/releases/download/"):
            errors.append(f"latest.json: bad {platform} download URL {url!r}")
        if f"/v{version}/" not in url:
            errors.append(f"latest.json: {platform} URL is not for version {version}")
        if not HEX64.match(sha256s.get(platform, "")):
            errors.append(f"latest.json: missing/malformed sha256s.{platform}")
    extra = set(downloads) ^ set(sha256s)
    if extra:
        errors.append(f"latest.json: downloads/sha256s platform mismatch {sorted(extra)}")
    return errors


def check_models(data):
    errors = []
    revision = data.get("revision", "")
    if not re.fullmatch(r"[0-9a-f]{40}", revision or ""):
        errors.append(f"models.json: revision must be a pinned commit, got {revision!r}")
    seen = set()
    for group in ("models", "fullModels"):
        entries = data.get(group) or []
        if not entries:
            errors.append(f"models.json: {group} is empty")
        for entry in entries:
            label = f"models.json {group}/{entry.get('id')}"
            if entry.get("id") in seen:
                errors.append(f"{label}: duplicate id")
            seen.add(entry.get("id"))
            expected = (
                "https://huggingface.co/ggerganov/whisper.cpp/resolve/"
                f"{revision}/{entry.get('file')}"
            )
            if entry.get("url") != expected:
                errors.append(f"{label}: url is not pinned to the revision")
            if not isinstance(entry.get("size"), int) or entry["size"] <= 0:
                errors.append(f"{label}: size must be a positive integer")
            if not HEX64.match(entry.get("sha256", "")):
                errors.append(f"{label}: missing/malformed sha256")
    return errors


def main():
    errors = check_latest(json.loads((ROOT / "latest.json").read_text()))
    errors += check_models(json.loads((ROOT / "models.json").read_text()))
    plugin = json.loads((ROOT / "plugin.json").read_text())
    latest = json.loads((ROOT / "latest.json").read_text())
    if plugin.get("version") != latest.get("version"):
        errors.append("plugin.json and latest.json versions differ")
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print("metadata ok: latest.json sha256s + pinned models.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
