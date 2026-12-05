"""Smoke test: build a vault in a temp dir and check structure, tags, links, idempotency."""
import glob, json, os, re, subprocess, sys, tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "setup_vault.py"


def run(vault, home, *extra):
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home))
    out = subprocess.run([sys.executable, str(SCRIPT), "--path", str(vault), *extra],
                         capture_output=True, text=True, check=True, env=env)
    return json.loads(out.stdout)


def main():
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
