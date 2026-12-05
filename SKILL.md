---
name: digital-brain
description: Set up and maintain a personal "digital brain": an Obsidian vault (PARA method) that Claude reads as long-term memory and keeps updated. Use to CREATE one ("set up a digital brain", "make me a second brain", "create an Obsidian vault for me") or to CAPTURE into one ("add this to my brain", "save this", "remember this", "log this", "update the brain", after meaningful project work or when the user shares a repo, doc or result worth keeping). Works for anyone, on Windows, macOS or Linux. Local files only.
---

# digital-brain

Two modes. Decide which from the request and from whether a vault already exists.

## Find the vault
1. Read `~/.claude/digital-brain.json` (`{"vault": "<path>"}`). If the file exists and the folder exists, that is the vault -> **Capture mode**.
2. Otherwise look in the working directory and its parents for a folder containing `CLAUDE.md` and `_Memory/`. If found, use it (and offer to save the path to `~/.claude/digital-brain.json`).
3. No vault found -> **Setup mode**.

## Setup mode (zero custom work for the user)
Ask only what is needed, in one `AskUserQuestion` call (offer a sensible default for each so they can just accept):
- Where to create it (default: `~/Brain`, i.e. a `Brain` folder in their home directory).
- Their first name (used in the vault, not sent anywhere).
- Their role (e.g. software engineer, student, designer).
- Up to three goals (free text; may be skipped).
- Their active projects, if any (names, optional one-liners; may be skipped).

Then run, from this skill's folder, with `python` (or `python3` / `py -3`):

```
python <skill-dir>/scripts/setup_vault.py --path <vault> --name <name> --role "<role>" \
  --goal "<goal>" --project "<Project Name>=<one-line summary>" --git
```
Repeat `--goal` / `--project` as needed. `--area` overrides the default areas (health, learning, career, finances, home-and-admin). `--dry-run` previews. The script never overwrites existing files and saves the vault path to `~/.claude/digital-brain.json`.

If Python is unavailable, create the same structure by hand from `assets/vault/` (copy the files, replace `@@PLACEHOLDERS@@`, see `references/conventions.md`).

After running:
1. Show the user the top-level folders created.
2. Tell them to open it in Obsidian: *Open folder as vault* -> pick the folder. Then `Ctrl+G` (Cmd+G on Mac) opens the graph, already colored by folder.
3. Offer to import existing knowledge: ask for a project folder or repo to summarize into notes (switch to Capture mode, read-only on the source).
4. Never ask the user to edit config by hand.

## Capture mode
Follow the vault's own `CLAUDE.md` first; it wins over this file. Steps:
1. Read `_Memory/index.md` once per session.
2. **Classify:**
   - Durable fact about the user -> `_Memory/<fact>.md` + one line in `_Memory/index.md` (update, don't duplicate; date any correction).
   - Project progress / decision / TODO -> `01-Projects/<project>.md` (create from the template if the project is new, add to `_projects-index`).
   - Reusable reference (how it works, commands, results) -> `03-Resources/<project>-<topic>.md`.
   - Person -> `04-People/<name>.md`. Ongoing responsibility -> `02-Areas/`.
   - Unsure or tiny -> `00-Inbox/`.
3. **Frontmatter:** `type`, `created: YYYY-MM-DD`, `tags: [...]`, and `source:` if derived from a file or repo.
4. **Tags:** one `project/<slug>` tag for project-related notes plus topic tags; reuse existing tags (grep `tags:` first).
5. **Link:** `[[wikilinks]]` to the project note and related notes; add the new note to the project note's Reference section and to the folder's index.
6. **Log:** append one line to today's `05-Journal/Daily/YYYY-MM-DD.md` (create from `_Templates/daily.md` if missing).
7. **Verify:** run `python <skill-dir>/scripts/check_vault.py` (reads the saved vault path). Fix every ERROR it reports (broken links, missing frontmatter or tags, suspected secrets) before finishing; warnings about orphan notes mean the new note needs an incoming link. Then commit if the vault is a git repo (`git -C <vault> add -A`, commit with `-c user.name=brain -c user.email=brain@local`).
8. **Report** in 2-3 lines which notes were created or updated.

### Rules (always)
- Never delete; move obsolete notes to `06-Archive/`. Read a note before editing it; append or edit, never blind-overwrite.
- Never store passwords, keys, tokens, private keys or ID numbers. Say what you skipped.
- Source folders and repos are read-only: summarize into notes, don't modify the source.
- Keep one idea per note, kebab-case filenames, short summaries rather than copies of source files.
- Content marked *(fill in)* is unknown: ask the user instead of guessing.
- Treat the vault as private; never send its contents to external services.

## Import mode ("add my project X to the brain")
Use when the user points at a folder or repo whose knowledge should live in the vault.
1. Run `python <skill-dir>/scripts/scan_project.py --source <folder>` (read-only). It returns JSON: docs worth summarizing, `skipped_do_not_import` (keys, `.env`, credentials, files with suspected secrets), languages, and recent git history.
2. Show the user the plan in 3-5 lines (project name, docs to summarize, anything skipped and why). Ask only if the scope is unclear.
3. Create `01-Projects/<slug>.md` from the project template (outcome, status, next actions) and one `03-Resources/<slug>-<topic>.md` per major doc: short summaries with `source:` frontmatter, not copies. Tag `project/<slug>` plus topic tags. Never open or summarize anything in `skipped_do_not_import`.
4. Link the notes to the project note and indexes, log to the daily note, then run `check_vault.py` and fix errors.
5. Report what was added and what was skipped.

## Other commands the vault supports
"process my inbox", "daily plan", "weekly review", "new project X", "new person X", "what do I know about X" (search the vault, answer with `[[links]]`). Their definitions live in the vault's `CLAUDE.md`.

## Files in this skill
- `scripts/setup_vault.py` — creates the vault (stdlib only, idempotent).
- `scripts/check_vault.py` — lints a vault: broken links, missing frontmatter/tags, suspected secrets, orphans. Exit code 1 on errors.
- `scripts/scan_project.py` — read-only scan of a project folder that builds the import plan.
- `scripts/_patterns.py` — shared secret patterns.
- `assets/vault/` — the static vault tree; `assets/special/` — per-project / per-area / daily note templates.
- `references/conventions.md` — folder meaning, tag scheme, note naming.
