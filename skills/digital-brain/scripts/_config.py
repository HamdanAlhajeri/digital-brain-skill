"""Where the saved vault path lives, and how the scripts find the vault. Standard library only.

The saved path is `~/.claude/digital-brain.json` ({"vault": "<path>"}). Set the environment
variable DIGITAL_BRAIN_CONFIG to use another file (for tests, or to keep several vaults apart).
"""
import json, os
from pathlib import Path


def config_path():
    env = os.environ.get("DIGITAL_BRAIN_CONFIG")
    return Path(env).expanduser() if env else Path.home() / ".claude" / "digital-brain.json"


def saved_vault():
    """The saved vault path, or None if there is no readable config. Never raises."""
    try:
        data = json.loads(config_path().read_text(encoding="utf-8-sig"))
        return Path(data["vault"]).expanduser() if data.get("vault") else None
    except (OSError, ValueError, TypeError, KeyError, AttributeError):
        return None


def is_vault(folder):
    return (folder / "CLAUDE.md").is_file() and (folder / "_Memory").is_dir()


def locate(start=None):
    """Return (vault, how): how is 'cwd' when the current folder is inside a vault (that vault
    wins, so working inside a vault always means that vault), else 'config' for the saved path,
    else (None, None)."""
    here = Path(start or Path.cwd()).resolve()
    for d in [here, *here.parents]:
        if is_vault(d):
            return d, "cwd"
    saved = saved_vault()
    if saved and saved.is_dir():
        return saved.resolve(), "config"
    return None, None


def save(vault):
    cfg = config_path()
    cfg.parent.mkdir(parents=True, exist_ok=True)
    cfg.write_text(json.dumps({"vault": str(vault)}, indent=2), encoding="utf-8")
    return cfg
