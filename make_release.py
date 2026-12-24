#!/usr/bin/env python3
"""Build and zip the plugin for the current platform.
Usage: python3 make_release.py [linux|windows|macos]
Produces langplayer-whisper-plugin-<platform>.zip containing the executable,
plugin.json, README.md and LICENSE."""
import platform, shutil, subprocess, sys, zipfile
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
with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
    z.write(found, exe)
    for name in ("plugin.json","README.md","LICENSE"): z.write(root/name, name)
print(out, out.stat().st_size, "bytes")
