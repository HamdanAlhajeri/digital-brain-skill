# digital-brain

A Claude skill that sets up a personal "digital brain" for you: an Obsidian vault (PARA method) that Claude reads as long-term memory and keeps up to date. Install the skill, say "set up a digital brain", answer one short set of questions, and open the folder in Obsidian.

## Install
**As a plugin (recommended).** In Claude Code:

```
/plugin marketplace add HamdanAlhajeri/digital-brain-skill
/plugin install digital-brain@digital-brain-skill
```

**Manually.** Copy the skill folder into your Claude skills folder:

```bash
git clone https://github.com/HamdanAlhajeri/digital-brain-skill
cp -r digital-brain-skill/skills/digital-brain ~/.claude/skills/digital-brain
```

On Windows PowerShell: `Copy-Item -Recurse digital-brain-skill\skills\digital-brain $HOME\.claude\skills\digital-brain`. Requires Python 3.10+ (standard library only) and [Obsidian](https://obsidian.md). Use one install method, not both.

## Use
- **Create:** "Set up a digital brain for me." Claude asks where to put it, your name and role, up to three goals and your projects, then builds the vault.
- **Open:** in Obsidian choose *Open folder as vault*. Press `Ctrl+G` (`Cmd+G` on Mac) for the graph, already colored by folder with project tags as hubs.
- **Capture:** "Add this to my brain", "remember this", "save this". Claude classifies it, writes a tagged note, links it, updates the index and logs it in today's daily note.
- Also supported by the vault's `CLAUDE.md`: "process my inbox", "daily plan", "weekly review", "new project X", "what do I know about X".

## Check and import
```bash
python skills/digital-brain/scripts/check_vault.py            # lint your vault (broken links, missing tags, suspected secrets, orphans)
python skills/digital-brain/scripts/scan_project.py --source ~/code/my-project   # read-only import plan for a project folder
```
Say "add my project X to the brain" and Claude runs the scan, skips anything sensitive (keys, `.env`, credentials), and writes short tagged notes with a `source:` path.

## What you get
PARA folders with indexes, `CLAUDE.md` assistant rules, `_Memory` pre-filled from your answers, project and area notes, templates, today's daily note, an Obsidian config with the graph set up, and optional git history (`--git`).

## Run the script directly
```bash
python skills/digital-brain/scripts/setup_vault.py --path ~/Brain --name Sam --role "Data engineer" \
  --goal "Ship v2" --project "Pipeline v2=Rebuild ingestion" --git
```
`--dry-run` previews. Existing files are never overwritten; re-running is safe. The vault path is saved to `~/.claude/digital-brain.json` so the skill finds it from any folder.

## Privacy
Everything is local files. The skill never sends vault contents anywhere, and its rules forbid storing passwords, keys or ID numbers.

## Test
```bash
python tests/smoke_test.py
```

## License
MIT, see [LICENSE](LICENSE).
