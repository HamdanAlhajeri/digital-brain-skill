#!/usr/bin/env python3
"""Lint a digital-brain vault. Read-only. Standard library only.

Errors (exit code 1): broken [[wikilinks]], notes missing frontmatter or tags, suspected secrets.
Warnings: orphan notes (nothing links to them).
Links to attachments (![[diagram.png]], [[paper.pdf]]) count as valid when the file exists.

  python check_vault.py                 # saved vault (~/.claude/digital-brain.json) or the current folder
  python check_vault.py --vault ~/Brain --json
"""
import argparse, json, os, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _config import locate  # noqa: E402
from _patterns import find_secrets  # noqa: E402

SKIP_DIRS = {".git", ".obsidian", ".trash", "node_modules"}
ARCHIVE = "06-Archive"  # archived notes are valid link targets but are not checked themselves
NO_TAG_CHECK = {"README.md", "CLAUDE.md"}
NOT_ORPHAN_CHECKED = {"Home", "README", "CLAUDE"}


def find_vault(arg):
    if arg:
        return Path(arg).expanduser().resolve()
    vault, _ = locate()
    if vault is None:
        sys.exit("No vault found: pass --vault PATH")
    return vault


def strip_code(text):
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    return re.sub(r"`[^`\n]*`", "", text)


def frontmatter(text):
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    return text[4:end] if end != -1 else None


def check(vault):
    if not vault.is_dir():
        sys.exit(f"Not a folder: {vault}")
    notes, files, archived = {}, set(), set()
    for root, dirs, names in os.walk(vault):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for n in names:
            f = Path(root) / n
            rel = f.relative_to(vault).as_posix()
            if f.suffix.lower() != ".md":
                files.update((rel, n))
            elif rel.startswith(ARCHIVE + "/"):
                archived.update((rel[:-3], f.stem))
            else:
                notes[rel] = f.read_text(encoding="utf-8-sig", errors="replace")
    stems = {Path(r).stem for r in notes}
    paths = {r[:-3] for r in notes}
    errors, warnings, inbound = [], [], {s: 0 for s in stems}

    for rel, text in notes.items():
        is_template = rel.startswith("_Templates/")
        body = strip_code(text)
        if not is_template and rel != "CLAUDE.md":
            for target in re.findall(r"\[\[([^\]|#^]+)", body):
                target = target.strip()
                if target.lower().endswith(".md"):
                    target = target[:-3]
                name = Path(target).name
                if target in files or name in files or target in archived or name in archived:
                    continue
                if target in paths or name in stems:
                    if name in inbound:
                        inbound[name] += 1
                else:
                    errors.append({"file": rel, "problem": f"broken link [[{target}]]"})
        if not is_template and rel not in NO_TAG_CHECK:
            fm = frontmatter(text)
            if fm is None:
                errors.append({"file": rel, "problem": "missing frontmatter"})
            elif not re.search(r"^tags:", fm, re.M):
                errors.append({"file": rel, "problem": "frontmatter has no tags"})
        for label, line in find_secrets(text):
            errors.append({"file": rel, "problem": f"suspected secret ({label}) on line {line}"})

    for rel in notes:
        stem = Path(rel).stem
        if (rel.startswith(("_Templates/", "05-Journal/")) or stem in NOT_ORPHAN_CHECKED
                or stem.startswith("_")):
            continue
        if inbound.get(stem, 0) == 0:
            warnings.append({"file": rel, "problem": "orphan: no note links here"})
    return {"vault": str(vault), "notes": len(notes), "errors": errors, "warnings": warnings}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vault")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    a = ap.parse_args()
    r = check(find_vault(a.vault))
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        print(f"{r['vault']}: {r['notes']} notes, {len(r['errors'])} errors, {len(r['warnings'])} warnings")
        for kind in ("errors", "warnings"):
            for item in r[kind]:
                print(f"  {kind[:-1].upper()}: {item['file']}: {item['problem']}")
    sys.exit(1 if r["errors"] or (a.strict and r["warnings"]) else 0)


if __name__ == "__main__":
    main()
