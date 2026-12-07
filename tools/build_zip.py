#!/usr/bin/env python3
"""Build dist/digital-brain-<version>.zip: the skill folder, ready to upload as a Claude skill.

The zip holds one top-level folder, `digital-brain/`, with SKILL.md at its root. Caches and
editor files are left out. Standard library only.

  python tools/build_zip.py            # prints the path of the zip
"""
import json, sys, zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "digital-brain"
EXCLUDE_DIRS = {"__pycache__", ".pytest_cache"}
EXCLUDE_NAMES = {".DS_Store", "Thumbs.db"}


def files():
    for f in sorted(SKILL.rglob("*")):
        rel = f.relative_to(SKILL)
        if f.is_dir() or set(rel.parts) & EXCLUDE_DIRS or f.name in EXCLUDE_NAMES or f.suffix == ".pyc":
            continue
        yield f, rel


def main():
    version = json.loads((REPO / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
    out = REPO / "dist" / f"digital-brain-{version}.zip"
    out.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f, rel in files():
            info = zipfile.ZipInfo(("digital-brain/" + rel.as_posix()), date_time=(2020, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o755 if f.suffix == ".py" else 0o644) << 16
            z.writestr(info, f.read_bytes())
    print(out)
    return out


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
