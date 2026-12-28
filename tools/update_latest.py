#!/usr/bin/env python3
"""Rewrite latest.json from a published GitHub release's asset digests.

Usage: python3 tools/update_latest.py v1.0.1

Run this after the Release workflow has published the platform zips for
a tag. It reads each asset's SHA-256 digest from the GitHub API (the
digest GitHub computed for the exact uploaded bytes) and writes
latest.json with the download URLs and per-platform sha256s, so
LangPlayer verifies every package it installs. Commit the result to
main; that push must not rebuild the release (see the workflow).
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "profile-palash/langplayer-plugin-whisper"
PLATFORMS = ("linux", "windows", "macos")


def latest_from_release(tag, release):
    version = tag.lstrip("v")
    assets = {a["name"]: a for a in release.get("assets", [])}
    downloads, sha256s = {}, {}
    for platform in PLATFORMS:
        name = f"langplayer-whisper-plugin-{platform}.zip"
        asset = assets.get(name)
        if not asset:
            raise SystemExit(f"release {tag} has no asset {name}")
        digest = asset.get("digest") or ""
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
            raise SystemExit(f"asset {name} has no sha256 digest: {digest!r}")
        downloads[platform] = asset["browser_download_url"]
        sha256s[platform] = digest.removeprefix("sha256:")
    return {"version": version, "downloads": downloads, "sha256s": sha256s}


def main(argv):
    if len(argv) != 2 or not re.fullmatch(r"v\d+\.\d+\.\d+", argv[1]):
        raise SystemExit(__doc__)
    tag = argv[1]
    request = urllib.request.Request(
        f"https://api.github.com/repos/{REPO}/releases/tags/{tag}",
        headers={"Accept": "application/vnd.github+json",
                 "User-Agent": "langplayer-whisper-update-latest"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        release = json.load(response)
    latest = latest_from_release(tag, release)
    (ROOT / "latest.json").write_text(json.dumps(latest, indent=2) + "\n")
    print(f"wrote latest.json for {tag} with sha256s for {', '.join(PLATFORMS)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
