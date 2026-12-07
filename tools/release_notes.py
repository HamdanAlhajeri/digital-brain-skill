#!/usr/bin/env python3
"""Print the CHANGELOG.md section for one version (used as the GitHub release notes).

  python tools/release_notes.py 1.0.0
Exits with an error if the version has no section, so a release cannot ship without notes.
"""
import re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def section(version, text=None):
    text = text if text is not None else (REPO / "CHANGELOG.md").read_text(encoding="utf-8")
    m = re.search(rf"^## \[?{re.escape(version)}\]?[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1).strip() if m else None


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: release_notes.py VERSION")
    notes = section(sys.argv[1].lstrip("v"))
    if not notes:
        sys.exit(f"CHANGELOG.md has no section for {sys.argv[1]}")
    print(notes)


if __name__ == "__main__":
    main()
