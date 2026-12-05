"""Smoke test: build a vault in a temp dir and check structure, tags, links, idempotency."""
import glob, json, os, re, subprocess, sys, tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "digital-brain"
SCRIPTS = SKILL / "scripts"
SCRIPT = SCRIPTS / "setup_vault.py"


def run(vault, home, *extra):
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home))
    out = subprocess.run([sys.executable, str(SCRIPT), "--path", str(vault), *extra],
                         capture_output=True, text=True, check=True, env=env)
    return json.loads(out.stdout)


def check_plugin_files():
    plugin = json.loads((REPO / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    market = json.loads((REPO / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    assert plugin["name"] == "digital-brain" and plugin["license"] == "MIT"
    entry = market["plugins"][0]
    assert entry["name"] == plugin["name"] and entry["version"] == plugin["version"]
    assert (REPO / entry["source"] / "skills" / entry["name"] / "SKILL.md").exists()


def check_skill_file():
    root = SKILL
    text = (root / "SKILL.md").read_text(encoding="utf-8")
    head = text.split("---")[1]
    for key in ("name:", "description:", "license: MIT"):
        assert key in head, f"SKILL.md frontmatter missing {key}"
    for ref in set(re.findall(r"`((?:scripts|references|assets)/[\w./-]+)`", text)):
        assert (root / ref.rstrip("/")).exists(), f"SKILL.md mentions missing file {ref}"
    for section in ("## Guardrails", "## Walk test", "## Import mode"):
        assert section in text, f"SKILL.md missing {section}"


def main():
    check_plugin_files()
    check_skill_file()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        vault, home = tmp / "My Brain", tmp / "home"
        home.mkdir()
        first = run(vault, home, "--name", "Zoë O'Neil", "--role", "Designer", "--goal", "Ship it",
                    "--project", "Portfolio Site=Rebuild", "--project", "C++ & Rust notes")
        assert first["created"] > 25 and not first["skipped_existing"]
        assert json.loads((home / ".claude" / "digital-brain.json").read_text())["vault"] == str(vault.resolve())
        again = run(vault, home)
        assert again["created"] == 0 and again["skipped_existing"], "re-run must not overwrite"
        assert not run(tmp / "dry", home, "--dry-run")["skipped_existing"] and not (tmp / "dry").exists()

        check = lambda *a: subprocess.run([sys.executable, str(SCRIPTS / "check_vault.py"), "--vault", str(vault), "--json", *a],
                                          capture_output=True, text=True)
        good = check()
        assert good.returncode == 0, good.stdout
        report = json.loads(good.stdout)
        assert not report["errors"] and not report["warnings"], report

        # the checker must catch problems
        bad_note = "\n".join(["---", "type: note", "---", "See [[does-not-exist]]",
                              "aws AKIA" + "ABCDEFGHIJKLMNOP", ""])
        (vault / "03-Resources" / "bad.md").write_text(bad_note, encoding="utf-8")
        bad = check()
        assert bad.returncode == 1
        problems = " ".join(e["problem"] for e in json.loads(bad.stdout)["errors"])
        assert "broken link" in problems and "no tags" in problems and "suspected secret" in problems, problems
        (vault / "03-Resources" / "bad.md").unlink()

        # project scan: imports docs, skips sensitive files
        proj = tmp / "demo project"
        (proj / "docs").mkdir(parents=True)
        (proj / "README.md").write_text("# Demo\nA demo.", encoding="utf-8")
        (proj / "docs" / "notes.md").write_text("api_key = 'sk-" + "a" * 30 + "'\n", encoding="utf-8")
        (proj / ".env").write_text("TOKEN=abc", encoding="utf-8")
        (proj / "app.py").write_text("print(1)", encoding="utf-8")
        scan = json.loads(subprocess.run([sys.executable, str(SCRIPTS / "scan_project.py"), "--source", str(proj)],
                                         capture_output=True, text=True, check=True).stdout)
        assert scan["slug"] == "demo-project" and scan["languages"] == {"Python": 1}
        assert [d["file"] for d in scan["docs_to_summarize"]] == ["README.md"]
        skipped = {x["file"] for x in scan["skipped_do_not_import"]}
        assert skipped == {".env", "docs/notes.md"}, skipped

        os.chdir(vault)
        mds = [f for f in glob.glob("**/*.md", recursive=True)]
        names = {Path(f).stem for f in mds}
        for f in mds + glob.glob(".obsidian/*.json"):
            text = Path(f).read_text(encoding="utf-8")
            assert "@@" not in text, f"placeholder left in {f}"
            if f.endswith(".json"):
                json.loads(text)
                continue
            if f.startswith("_Templates") or f == "CLAUDE.md":
                continue
            for link in re.findall(r"\[\[([^\]|#]+)", text):
                assert Path(link).name in names, f"broken link {link} in {f}"
            if f != "README.md":
                assert text.startswith("---") and "tags:" in text.split("---")[1], f"missing tags: {f}"
        assert "tags: [project/c-rust-notes, project-note]" in Path("01-Projects/c-rust-notes.md").read_text(encoding="utf-8")
        os.chdir(tmp.parent)  # leave the vault so Windows can delete it
    print("ok")


if __name__ == "__main__":
    main()
