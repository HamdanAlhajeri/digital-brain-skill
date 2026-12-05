#!/usr/bin/env python3
"""Create a ready-to-use Obsidian "digital brain" vault from the bundled templates.

Standard library only. Never overwrites existing files. Safe to re-run.

Example:
  python setup_vault.py --path ~/Brain --name Sam --role "Data engineer" \
      --goal "Ship the v2 pipeline" --project "Pipeline v2=Rebuild ingestion" --git
"""
import argparse, datetime, json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
ASSETS = HERE / "assets"
SPECIAL = {"project-note.md", "area-note.md", "daily-note.md"}
DEFAULT_AREAS = ["health", "learning", "career", "finances", "home-and-admin"]


def slug(text):
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", text.lower())).strip("-") or "untitled"


def fill(text, values):
    for k, v in values.items():
        text = text.replace("@@" + k + "@@", v)
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--path", required=True, help="vault folder (created if missing)")
    ap.add_argument("--name", default="My")
    ap.add_argument("--role", default="*(fill in)*")
    ap.add_argument("--goal", action="append", default=[])
    ap.add_argument("--project", action="append", default=[], help='"Name" or "Name=one-line summary"')
    ap.add_argument("--area", action="append", default=[])
    ap.add_argument("--git", action="store_true", help="git init and first commit")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    vault = Path(a.path).expanduser().resolve()
    today = datetime.date.today()
    date = today.isoformat()
    longdate = today.strftime("%A, %B ") + str(today.day)

    projects = []
    for p in a.project:
        name, _, line = p.partition("=")
        name = name.strip()
        projects.append((name, slug(name), line.strip() or "*(fill in)*"))
    areas = a.area or DEFAULT_AREAS
    goals = a.goal or []
    goal_lines = [f"{i}. {g}" for i, g in enumerate(goals, 1)]
    for i in range(len(goals) + 1, 4):
        goal_lines.append(f"{i}. *(add a goal)*")

    values = {
        "NAME": a.name, "ROLE": a.role, "DATE": date, "LONGDATE": longdate,
        "GOALS": "\n".join(goal_lines),
        "FOCUS": "\n".join(f"- {n}" for n, _, _ in projects) or "- *(fill in: what are you working on now?)*",
        "PROJECT_LINKS": "\n".join(f"- [[{s}]]" for _, s, _ in projects) or "- *(projects appear here as you add them)*",
        "PROJECT_ONELINERS": "\n".join(f"- [[{s}]] — {l}" for _, s, l in projects) or "- *(none yet)*",
        "PROJECT_LIST": "\n".join(f"- [[{s}]]" for _, s, _ in projects) or "- *(none yet — say \"new project X\")*",
        "AREA_LIST": "\n".join(f"- [[{slug(x)}]]" for x in areas),
    }

    created, skipped = [], []

    def write(rel, content):
        dest = vault / rel
        if dest.exists():
            skipped.append(rel)
            return
        created.append(rel)
        if not a.dry_run:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8", newline="\n")

    # static tree
    base = ASSETS / "vault"
    for f in sorted(base.rglob("*")):
        if f.is_dir() or f.name in SPECIAL:
            continue
        rel = f.relative_to(base).as_posix()
        if rel == "gitignore.txt":
            rel = ".gitignore"
        text = f.read_text(encoding="utf-8")
        write(rel, fill(text, values) if f.suffix in (".md", ".txt", ".json") else text)

    # dynamic notes
    proj_tpl = (ASSETS / "special" / "project-note.md").read_text(encoding="utf-8")
    for n, s, _ in projects:
        write(f"01-Projects/{s}.md", fill(proj_tpl, {**values, "SLUG": s, "TITLE": n}))
    area_tpl = (ASSETS / "special" / "area-note.md").read_text(encoding="utf-8")
    for x in areas:
        write(f"02-Areas/{slug(x)}.md", fill(area_tpl, {**values, "SLUG": slug(x), "TITLE": x.replace('-', ' ').title()}))
    write(f"05-Journal/Daily/{date}.md", fill((ASSETS / "special" / "daily-note.md").read_text(encoding="utf-8"), values))
    for keep in ("05-Journal/Weekly/.gitkeep", "06-Archive/.gitkeep"):
        write(keep, "")

    if not a.dry_run:
        cfg = Path.home() / ".claude" / "digital-brain.json"
        cfg.parent.mkdir(parents=True, exist_ok=True)
        cfg.write_text(json.dumps({"vault": str(vault)}, indent=2), encoding="utf-8")
        if a.git and not (vault / ".git").exists():
            try:
                git = ["git", "-C", str(vault)]
                subprocess.run(git + ["init", "-q"], check=True)
                subprocess.run(git + ["add", "-A"], check=True)
                subprocess.run(git + ["-c", "user.name=brain", "-c", "user.email=brain@local",
                                      "commit", "-qm", "Initial digital brain setup"], check=True)
            except (OSError, subprocess.CalledProcessError) as e:
                print("git step skipped:", e, file=sys.stderr)

    print(json.dumps({"vault": str(vault), "created": len(created), "skipped_existing": skipped,
                      "dry_run": a.dry_run}, indent=2))


if __name__ == "__main__":
    main()
