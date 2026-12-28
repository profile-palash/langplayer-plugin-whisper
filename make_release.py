#!/usr/bin/env python3
"""Build and zip the plugin for the current platform.
Usage: python3 make_release.py [linux|windows|macos]
Produces langplayer-whisper-plugin-<platform>.zip containing the executable,
plugin.json, models.json, README.md and LICENSE, and prints the zip's
SHA-256 (the value that must end up in latest.json under sha256s).

The zip is deterministic (fixed order, timestamps and permissions), so
rebuilding the same sources and executable gives the same hash. The
executable keeps its execute permission inside the zip.
"""
import hashlib, platform, subprocess, sys, zipfile
from pathlib import Path
root = Path(__file__).resolve().parent
plat = sys.argv[1] if len(sys.argv) > 1 else {"Linux":"linux","Windows":"windows","Darwin":"macos"}[platform.system()]
build = root / "build"
subprocess.run(["cmake","-S",str(root),"-B",str(build),"-DCMAKE_BUILD_TYPE=Release"],check=True)
subprocess.run(["cmake","--build",str(build),"--config","Release","--parallel"],check=True)
exe = "langplayer-whisper-plugin.exe" if plat=="windows" else "langplayer-whisper-plugin"
found = next(build.rglob(exe), None)
if not found: sys.exit(f"executable not found: {exe}")
out = root / f"langplayer-whisper-plugin-{plat}.zip"
FIXED_DATE_TIME = (2020, 1, 1, 0, 0, 0)
entries = [(found, exe, 0o755)] + [
    (root / name, name, 0o644)
    for name in ("plugin.json", "models.json", "README.md", "LICENSE")
]
with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
    for path, arcname, mode in entries:
        info = zipfile.ZipInfo(arcname, date_time=FIXED_DATE_TIME)
        info.external_attr = mode << 16
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, path.read_bytes())
digest = hashlib.sha256(out.read_bytes()).hexdigest()
print(out, out.stat().st_size, "bytes")
print("sha256:", digest)
