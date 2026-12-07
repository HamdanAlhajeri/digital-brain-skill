#!/usr/bin/env python3
"""Read-only scan of a project folder, producing a JSON import plan for the vault.

It never modifies the source. It lists the docs worth summarizing, files that must be SKIPPED
(keys, .env, credentials, files containing suspected secrets), languages, and recent git history.
Claude then reads the proposed docs and writes short, tagged, linked notes (see SKILL.md).

  python scan_project.py --source ~/code/my-project
"""
import argparse, collections, json, os, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _patterns import SENSITIVE_NAMES, find_secrets  # noqa: E402

SKIP_DIRS = {".git", "node_modules", "venv", ".venv", "__pycache__", "build", "dist", "target",
             ".idea", ".vscode", "site-packages", "log", "logs", ".runtime", ".tox", ".mypy_cache",
             ".pytest_cache", ".next", ".cache", "coverage", "vendor"}
DOC_EXT = {".md", ".rst", ".txt", ".adoc"}
CODE_EXT = {".py": "Python", ".js": "JavaScript", ".ts": "TypeScript", ".java": "Java", ".c": "C",
            ".cpp": "C++", ".cs": "C#", ".go": "Go", ".rs": "Rust", ".sh": "Shell", ".ps1": "PowerShell",
            ".rb": "Ruby", ".php": "PHP", ".kt": "Kotlin", ".swift": "Swift", ".ipynb": "Notebook"}
MAX_DOC_BYTES = 200_000
PRIORITY = ("readme", "handover", "architecture", "design", "overview", "guide", "plan", "changelog")


def slug(text):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", text.lower())).strip("-") or "project"


def git(src, *args):
    try:
        out = subprocess.run(["git", "-C", str(src), *args], capture_output=True, text=True, timeout=20)
        return out.stdout.strip() if out.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def walk(src):
    """Files under src in a stable order, never descending into SKIP_DIRS or symlinked folders."""
    for root, dirs, names in os.walk(src):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not os.path.islink(os.path.join(root, d)))
        for n in sorted(names):
            f = Path(root) / n
            if f.is_file():
                yield f


def scan(src):
    docs, skipped, langs = [], [], collections.Counter()
    for f in walk(src):
        rel = f.relative_to(src)
        if SENSITIVE_NAMES.search(f.name):
            skipped.append({"file": rel.as_posix(), "reason": "sensitive file name"})
            continue
        ext = f.suffix.lower()
        if ext in CODE_EXT:
            langs[CODE_EXT[ext]] += 1
        if ext in DOC_EXT:
            try:
                size = f.stat().st_size
            except OSError:
                continue
            if size > MAX_DOC_BYTES:
                skipped.append({"file": rel.as_posix(), "reason": f"too large ({size} bytes)"})
                continue
            hits = find_secrets(f.read_text(encoding="utf-8", errors="replace"))
            if hits:
                skipped.append({"file": rel.as_posix(),
                                "reason": "suspected secret: " + ", ".join(sorted({h[0] for h in hits}))})
                continue
            docs.append({"file": rel.as_posix(), "bytes": size,
                         "priority": any(p in f.name.lower() for p in PRIORITY) or rel.parts[0] == f.name})
    docs.sort(key=lambda d: (not d["priority"], d["file"]))
    log = git(src, "log", "--format=%as %s", "-n", "15")
    return {
        "source": str(src), "project_name": src.name, "slug": slug(src.name),
        "docs_to_summarize": docs[:40], "docs_omitted": max(0, len(docs) - 40),
        "skipped_do_not_import": skipped,
        "languages": dict(langs.most_common(6)),
        "git": {"is_repo": bool(git(src, "rev-parse", "--git-dir")),
                "remote": re.sub(r"//[^/@]+@", "//", git(src, "remote", "get-url", "origin")),
                "recent_commits": log.splitlines()},
        "suggested_notes": [f"01-Projects/{slug(src.name)}.md (outcome, status, next actions)",
                            f"03-Resources/{slug(src.name)}-<topic>.md per major doc"],
        "suggested_tags": [f"project/{slug(src.name)}"] + [l.lower() for l in list(langs)[:2]],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True)
    a = ap.parse_args()
    src = Path(a.source).expanduser().resolve()
    if not src.is_dir():
        sys.exit(f"Not a folder: {src}")
    print(json.dumps(scan(src), indent=2))


if __name__ == "__main__":
    main()
