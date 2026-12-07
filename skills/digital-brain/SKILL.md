---
name: digital-brain
description: Set up and maintain a personal "digital brain": an Obsidian vault (PARA method) that Claude reads as long-term memory and keeps updated. Use to CREATE one ("set up a digital brain", "make me a second brain", "create an Obsidian vault for me") or to CAPTURE into one ("add this to my brain", "save this", "remember this", "log this", "update the brain", after meaningful project work or when the user shares a repo, doc or result worth keeping). Works for anyone, on Windows, macOS or Linux. Local files only.
license: MIT
---

# digital-brain

Two modes. Decide which from the request and from whether a vault already exists.

## Find the vault
Run `python <skill-dir>/scripts/find_vault.py` (use `python3`, or `py -3` on Windows, if `python` is missing). It prints JSON:
- `"vault": "<path>"` -> **Capture mode** on that folder. `found_by` is `cwd` when the current folder is inside a vault (that vault always wins) or `config` for the saved path in `~/.claude/digital-brain.json` (or `$DIGITAL_BRAIN_CONFIG`).
- `"vault": null` -> **Setup mode**. If it has a `note` (saved path no longer exists), mention it.

Without Python: read `~/.claude/digital-brain.json` (`{"vault": "<path>"}`) yourself, or look for a folder with `CLAUDE.md` and `_Memory/` in the working directory and its parents.

## Setup mode (zero custom work for the user)
Ask only what is needed, in one `AskUserQuestion` call (offer a sensible default for each so they can just accept):
- Where to create it (default: `~/Brain`, i.e. a `Brain` folder in their home directory).
- Their first name (used in the vault, not sent anywhere).
- Their role (e.g. software engineer, student, designer).
- Up to three goals (free text; may be skipped).
- Their active projects, if any (names, optional one-liners; may be skipped).

Then run (with `python`, `python3` or `py -3`):

```
python <skill-dir>/scripts/setup_vault.py --path <vault> --name <name> --role "<role>" \
  --goal "<goal>" --project "<Project Name>=<one-line summary>" --git
```
Repeat `--goal` / `--project` as needed. `--area` overrides the default areas (health, learning, career, finances, home-and-admin). `--dry-run` previews. The script never overwrites existing files and saves the vault path to `~/.claude/digital-brain.json`. Leave out `--git` if `git` is not installed.

Read the JSON it prints:
- It exits with an error when the folder already has files and is not a vault. Tell the user, and only rerun with `--allow-nonempty` if they confirm that folder (an existing Obsidian vault is accepted without it; nothing is ever overwritten).
- `default_unchanged` means another vault is already saved as the default and was kept. Tell the user; rerun with `--make-default` only if they want the new vault to be the default.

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
7. **Verify:** run `python <skill-dir>/scripts/check_vault.py --vault <vault>`. Fix every ERROR it reports (broken links, missing frontmatter or tags, suspected secrets) before finishing; warnings about orphan notes mean the new note needs an incoming link. Then commit if the vault is a git repo (`git -C <vault> -c core.autocrlf=false add -A`, then commit with `-c user.name=brain -c user.email=brain@local`).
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

## Guardrails (common ways this goes wrong)
- **Don't over-file.** One note per idea, but search first (`grep -ril <topic> <vault>`): extend an existing note instead of creating a near-duplicate. A one-off task or a passing remark is not a project; put it in the daily note or `00-Inbox/`.
- **Don't copy, summarize.** Notes are short (aim for under ~60 lines), link to the `source:` for detail, and never paste whole docs, logs or code files.
- **Don't invent structure.** Reuse existing tags, folders and filenames. New tags only when no existing one fits; no new top-level folders.
- **Don't re-run setup on an existing vault.** If a vault exists, switch to Capture mode. Only run `setup_vault.py` on a different path if the user explicitly asks for a new or second vault; the saved default stays the old vault unless they ask for `--make-default`.
- **Don't restructure the user's existing notes or vault** (renames, moves, bulk edits) without showing a plan and getting a yes. Never rewrite git history.
- **Ask before big imports.** If the scan proposes more than about 10 notes, show the plan and let the user trim it.
- **Don't claim it's saved until it's checked.** Say "added" only after `check_vault.py` reports no errors.
- **Flag stale sources.** If a doc is older than the code or the repo's recent commits, note that in the note body instead of presenting it as current.
- **Don't ask more than needed.** Setup is one question set with defaults; capture is zero questions unless the right home is genuinely unclear.

## Walk test (self-check before you report done)
After **setup**:
- [ ] The vault folder has `CLAUDE.md`, `Home.md`, `_Memory/`, the numbered folders and `.obsidian/`.
- [ ] `_Memory/about-me.md` shows the user's real name, role and goals, with no `@@` left anywhere.
- [ ] `check_vault.py --vault <vault>` reports 0 errors, and `find_vault.py` run from any folder points to the vault (or you told the user the default was kept).
- [ ] You told the user how to open it in Obsidian and where the graph is.

After **capture** or **import**:
- [ ] Every new note has frontmatter with `type`, `created`, `tags` (including `project/<slug>` where it applies) and `source:` when derived from a file.
- [ ] The note is linked from the project note and listed in the folder index; nothing is an orphan.
- [ ] Today's daily note has a log line; `check_vault.py` reports 0 errors.
- [ ] Nothing from `skipped_do_not_import` was opened or summarized; no secret appears in any note.
- [ ] The source folder is unmodified (if it is a git repo, `git status` is unchanged).
- [ ] Your report names what was created, updated and skipped, in a few lines.

If any box fails, fix it before reporting. Fix the note, not the explanation.

## Other commands the vault supports
"process my inbox", "daily plan", "weekly review", "new project X", "new person X", "what do I know about X" (search the vault, answer with `[[links]]`). Their definitions live in the vault's `CLAUDE.md`.

## Files in this skill
- `scripts/find_vault.py` — prints where the vault is (current folder first, then the saved path).
- `scripts/setup_vault.py` — creates the vault (stdlib only, idempotent, never overwrites).
- `scripts/check_vault.py` — lints a vault: broken links, missing frontmatter/tags, suspected secrets, orphans. Exit code 1 on errors.
- `scripts/scan_project.py` — read-only scan of a project folder that builds the import plan.
- `scripts/_patterns.py` — shared secret patterns; `scripts/_config.py` — the saved-path file (`$DIGITAL_BRAIN_CONFIG` overrides it).
- `assets/vault/` — the static vault tree; `assets/special/` — per-project / per-area / daily note templates.
- `references/conventions.md` — folder meaning, tag scheme, note naming.
- `references/examples.md` — worked examples of setup, capture and import with the notes they produce.
