#!/usr/bin/env python3
"""Print where the digital-brain vault is, as JSON. Read-only. Standard library only.

  python find_vault.py            # {"vault": "...", "found_by": "config" | "cwd", "config": "..."}
                                  # or {"vault": null, ...} when there is no vault yet (-> setup)
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _config import config_path, locate, saved_vault  # noqa: E402


def main():
    vault, how = locate()
    saved = saved_vault()
    out = {"vault": str(vault) if vault else None, "found_by": how, "config": str(config_path())}
    if saved and not saved.is_dir():
        out["note"] = f"saved path {saved} no longer exists"
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
