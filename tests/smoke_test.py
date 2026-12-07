"""Smoke test: build vaults in a temp dir and check structure, tags, links, safety and packaging.

Never touches the real vault: every script runs with HOME, USERPROFILE and DIGITAL_BRAIN_CONFIG
pointing into the temp dir.
"""
import glob, json, os, re, subprocess, sys, tempfile, zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "digital-brain"
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(REPO / "tools"))
import release_notes  # noqa: E402

ENV = {}


def script(name, *args, check=True, cwd=None):
    out = subprocess.run([sys.executable, str(SCRIPTS / name), *map(str, args)],
                         capture_output=True, text=True, env=dict(os.environ, **ENV), cwd=cwd)
    if check and out.returncode != 0:
        raise AssertionError(f"{name} failed ({out.returncode}): {out.stderr}")
    return out


def setup(vault, *extra, check=True):
    out = script("setup_vault.py", "--path", vault, *extra, check=check)
    return json.loads(out.stdout) if out.returncode == 0 else out


def lint(vault):
    out = script("check_vault.py", "--vault", vault, "--json", check=False)
    return out.returncode, json.loads(out.stdout)


def check_plugin_files():
    plugin = json.loads((REPO / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    market = json.loads((REPO / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    assert plugin["name"] == "digital-brain" and plugin["license"] == "MIT"
    assert re.fullmatch(r"\d+\.\d+\.\d+", plugin["version"]), plugin["version"]
    entry = market["plugins"][0]
    assert entry["name"] == plugin["name"] and entry["version"] == plugin["version"]
    assert (REPO / entry["source"] / "skills" / entry["name"] / "SKILL.md").exists()
    notes = release_notes.section(plugin["version"])
    assert notes, f"CHANGELOG.md has no section for {plugin['version']}"
    released = re.findall(r"^## \[(\d+\.\d+\.\d+)\]", (REPO / "CHANGELOG.md").read_text(encoding="utf-8"), re.M)
    assert released[0] == plugin["version"], "newest CHANGELOG version must match plugin.json"


def check_skill_file():
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert text.startswith("---\n"), "SKILL.md must start with frontmatter"
    head = text.split("---")[1]
    keys = {line.split(":", 1)[0] for line in head.strip().splitlines() if re.match(r"^[a-z-]+:", line)}
    assert keys <= {"name", "description", "license", "allowed-tools", "metadata"}, keys
    name = re.search(r"^name:\s*(.+)$", head, re.M).group(1).strip()
    desc = re.search(r"^description:\s*(.+)$", head, re.M).group(1).strip()
    assert name == SKILL.name and re.fullmatch(r"[a-z0-9-]{1,64}", name), name
    assert len(desc) <= 1024 and "<" not in desc and ">" not in desc, "description too long or has < >"
    assert "license: MIT" in head
    for ref in set(re.findall(r"`((?:scripts|references|assets)/[\w./-]+)`", text)):
        assert (SKILL / ref.rstrip("/")).exists(), f"SKILL.md mentions missing file {ref}"
    for section in ("## Guardrails", "## Walk test", "## Import mode", "## Find the vault"):
        assert section in text, f"SKILL.md missing {section}"


def check_zip():
    out = subprocess.run([sys.executable, str(REPO / "tools" / "build_zip.py")],
                         capture_output=True, text=True, check=True)
    with zipfile.ZipFile(out.stdout.strip()) as z:
        names = z.namelist()
    assert "digital-brain/SKILL.md" in names and "digital-brain/scripts/setup_vault.py" in names
    assert all(n.startswith("digital-brain/") for n in names)
    assert not any("__pycache__" in n or n.endswith(".pyc") for n in names)
    assert release_notes.section("1.0.0", "## [1.0.0] - x\nnotes\n## [0.1.0]\nold") == "notes"


def check_vault_tree(vault):
    """No placeholders, valid JSON, every link resolves, every note tagged."""
    cwd = os.getcwd()
    os.chdir(vault)
    try:
        mds = glob.glob("**/*.md", recursive=True)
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
    finally:
        os.chdir(cwd)


def main():
    check_plugin_files()
    check_skill_file()
    check_zip()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        home = tmp / "home"
        home.mkdir()
        ENV.update(HOME=str(home), USERPROFILE=str(home))
        ENV.pop("DIGITAL_BRAIN_CONFIG", None)
        os.environ.pop("DIGITAL_BRAIN_CONFIG", None)
        default_cfg = home / ".claude" / "digital-brain.json"

        # 1. fresh setup, saved to the default config path
        vault = tmp / "My Brain"
        first = setup(vault, "--name", "Zoë O'Neil", "--role", "Designer", "--goal", "Ship it",
                      "--project", "Portfolio Site=Rebuild", "--project", "C++ & Rust notes")
        assert first["created"] > 25 and not first["skipped_existing"] and first["saved_as_default"]
        assert json.loads(default_cfg.read_text(encoding="utf-8"))["vault"] == str(vault.resolve())
        check_vault_tree(vault)
        assert "tags: [project/c-rust-notes, project-note]" in (vault / "01-Projects/c-rust-notes.md").read_text(encoding="utf-8")
        title = (vault / "README.md").read_text(encoding="utf-8").splitlines()[0]
        assert title == "# Zoë O'Neil's Digital Brain", ascii(title)

        # 2. idempotent, dry run writes nothing
        again = setup(vault)
        assert again["created"] == 0 and again["skipped_existing"], "re-run must not overwrite"
        dry = setup(tmp / "dry", "--dry-run")
        assert not dry["skipped_existing"] and not (tmp / "dry").exists() and not dry["saved_as_default"]

        # 3. find_vault reads the saved path; a second vault does not steal the default
        found = json.loads(script("find_vault.py").stdout)
        assert found["vault"] == str(vault.resolve()) and found["found_by"] == "config"
        second = setup(tmp / "Second", "--dry-run")
        assert not second["saved_as_default"]
        second = setup(tmp / "Second")
        assert not second["saved_as_default"] and second["default_unchanged"] == str(vault.resolve())
        assert json.loads(default_cfg.read_text(encoding="utf-8"))["vault"] == str(vault.resolve())
        assert setup(tmp / "Second", "--make-default")["saved_as_default"]
        assert json.loads(default_cfg.read_text(encoding="utf-8"))["vault"] == str((tmp / "Second").resolve())

        # 4. no name: sensible title, name left to fill in
        noname = tmp / "No Name"
        ENV["DIGITAL_BRAIN_CONFIG"] = str(tmp / "alt" / "cfg.json")
        assert setup(noname)["saved_as_default"]
        assert (tmp / "alt" / "cfg.json").exists(), "DIGITAL_BRAIN_CONFIG must be honoured"
        assert (noname / "README.md").read_text(encoding="utf-8").startswith("# My Digital Brain")
        assert "- Name: *(fill in)*" in (noname / "_Memory/about-me.md").read_text(encoding="utf-8")
        check_vault_tree(noname)
        inside = json.loads(script("find_vault.py", cwd=noname / "01-Projects").stdout)
        assert inside["vault"] == str(noname.resolve()) and inside["found_by"] == "cwd", inside

        # 5. refuses a non-empty folder that is not a vault, unless allowed; adopts Obsidian vaults
        busy = tmp / "Documents"
        busy.mkdir()
        (busy / "taxes.txt").write_text("x", encoding="utf-8")
        refused = setup(busy, check=False)
        assert refused.returncode != 0 and not (busy / "CLAUDE.md").exists()
        assert setup(busy, "--allow-nonempty")["created"] > 25
        obs = tmp / "Existing Obsidian"
        (obs / ".obsidian").mkdir(parents=True)
        (obs / ".obsidian" / "app.json").write_text('{"mine": true}', encoding="utf-8")
        setup(obs)
        assert json.loads((obs / ".obsidian" / "app.json").read_text(encoding="utf-8")) == {"mine": True}

        # 5b. --git makes one clean commit (skipped where git is missing)
        import shutil
        if shutil.which("git"):
            gv = tmp / "Git Vault"
            setup(gv, "--git")
            log = subprocess.run(["git", "-C", str(gv), "log", "--oneline"], capture_output=True, text=True)
            assert len(log.stdout.splitlines()) == 1, log.stdout
            status = subprocess.run(["git", "-C", str(gv), "status", "--porcelain"], capture_output=True, text=True)
            assert status.stdout.strip() == "", status.stdout

        # 6. a malformed config is treated as "no saved vault"
        (tmp / "alt" / "cfg.json").write_text("{not json", encoding="utf-8")
        assert json.loads(script("find_vault.py").stdout)["vault"] is None
        ENV.pop("DIGITAL_BRAIN_CONFIG")

        # 7. the checker: clean vault, then attachments, archive and BOM are fine, real problems caught
        code, report = lint(vault)
        assert code == 0 and not report["errors"] and not report["warnings"], report
        res = vault / "03-Resources"
        (res / "diagram.png").write_bytes(b"\x89PNG")
        (vault / "06-Archive" / "old-idea.md").write_text("---\ntags: [x]\n---\nold", encoding="utf-8")
        ok_note = "﻿---\ntype: note\ntags: [t]\n---\n![[diagram.png]] see [[old-idea]] and [[Home.md]]\n"
        (res / "ok.md").write_text(ok_note, encoding="utf-8")
        (res / "_resources-index.md").write_text(
            (res / "_resources-index.md").read_text(encoding="utf-8") + "- [[ok]]\n", encoding="utf-8")
        code, report = lint(vault)
        assert code == 0 and not report["errors"], report
        bad_note = "\n".join(["---", "type: note", "---", "See [[does-not-exist]] and ![[missing.png]]",
                              "aws AKIA" + "ABCDEFGHIJKLMNOP", ""])
        (res / "bad.md").write_text(bad_note, encoding="utf-8")
        code, report = lint(vault)
        problems = " ".join(e["problem"] for e in report["errors"])
        assert code == 1, report
        for expected in ("[[does-not-exist]]", "[[missing.png]]", "no tags", "suspected secret"):
            assert expected in problems, (expected, problems)
        (res / "bad.md").unlink()

        # 8. project scan: imports docs, skips sensitive files and dependency folders
        proj = tmp / "demo project"
        (proj / "docs").mkdir(parents=True)
        (proj / "node_modules" / "pkg").mkdir(parents=True)
        (proj / "README.md").write_text("# Demo\nA demo.", encoding="utf-8")
        (proj / "docs" / "notes.md").write_text("api_key = 'sk-" + "a" * 30 + "'\n", encoding="utf-8")
        (proj / "node_modules" / "pkg" / "README.md").write_text("# dep", encoding="utf-8")
        (proj / "node_modules" / "pkg" / "index.js").write_text("x", encoding="utf-8")
        (proj / ".env").write_text("TOKEN=abc", encoding="utf-8")
        (proj / "app.py").write_text("print(1)", encoding="utf-8")
        scan = json.loads(script("scan_project.py", "--source", proj).stdout)
        assert scan["slug"] == "demo-project" and scan["languages"] == {"Python": 1}, scan
        assert [d["file"] for d in scan["docs_to_summarize"]] == ["README.md"], scan
        assert {x["file"] for x in scan["skipped_do_not_import"]} == {".env", "docs/notes.md"}
        assert (proj / ".env").read_text(encoding="utf-8") == "TOKEN=abc", "scan must not modify source"
    print("ok")


if __name__ == "__main__":
    main()
