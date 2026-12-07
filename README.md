# digital-brain

[![ci](https://github.com/HamdanAlhajeri/digital-brain-skill/actions/workflows/ci.yml/badge.svg)](https://github.com/HamdanAlhajeri/digital-brain-skill/actions/workflows/ci.yml)
[![release](https://img.shields.io/github/v/release/HamdanAlhajeri/digital-brain-skill)](https://github.com/HamdanAlhajeri/digital-brain-skill/releases)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A Claude skill that sets up a personal "digital brain" for you: an Obsidian vault (PARA method) that Claude reads as long-term memory and keeps up to date. Install it, say **"set up a digital brain"**, answer one short set of questions, and open the folder in Obsidian. After that, say **"add this to my brain"** whenever something is worth keeping.

- **One step to set up.** One question set with defaults; no config to edit by hand.
- **Tagged and linked.** Every note gets frontmatter, a `project/<slug>` tag and links, so Obsidian's graph shows your projects as hubs.
- **Safe import.** "Add my project X to the brain" scans the folder read-only and skips keys, `.env` files and anything that looks like a secret.
- **Checked.** A vault checker catches broken links, untagged notes and leaked secrets before Claude says "saved".
- **Local only.** Plain Markdown files on your disk. Nothing is sent anywhere.

## Install

**Claude Code (recommended): as a plugin.**
```
/plugin marketplace add HamdanAlhajeri/digital-brain-skill
/plugin install digital-brain@digital-brain-skill
```

**Claude Code: manual copy.**
```bash
git clone https://github.com/HamdanAlhajeri/digital-brain-skill
cp -r digital-brain-skill/skills/digital-brain ~/.claude/skills/digital-brain
```
Windows PowerShell: `Copy-Item -Recurse digital-brain-skill\skills\digital-brain $HOME\.claude\skills\digital-brain`

**Claude apps (upload).** Download `digital-brain-<version>.zip` from the [latest release](https://github.com/HamdanAlhajeri/digital-brain-skill/releases/latest) and upload it in your Claude app's skill settings. There Claude works in its own sandbox, so the vault is built there: ask Claude for it as a zip and unzip it on your computer. For a vault that lives on your own disk and stays up to date, use Claude Code.

Use one install method, not two, or Claude sees the skill twice.

**Requirements:** Python 3.10 or newer (standard library only; `python`, `python3` or `py -3`), [Obsidian](https://obsidian.md) to browse the vault, and optionally `git` for history. Windows, macOS and Linux are tested in CI.

## Use
| Say | What happens |
| --- | --- |
| "Set up a digital brain for me" | One question set (folder, name, role, up to three goals, projects), then the vault is built and checked. |
| "Add this to my brain", "remember this", "save this" | Claude picks the right home, writes or extends a tagged note, links it, logs it in today's daily note and runs the checker. |
| "Add my project ~/code/app to the brain" | Read-only scan, a short plan, then a project note plus short reference notes with `source:` paths. |
| "Process my inbox", "daily plan", "weekly review", "what do I know about X", "new project X", "new person X" | Defined in the vault's own `CLAUDE.md`. |

Open the vault in Obsidian with **Open folder as vault**, then press `Ctrl+G` (`Cmd+G` on Mac) for the graph, already colored by folder.

## What you get
```
Brain/
├── CLAUDE.md            rules Claude follows in this vault
├── Home.md              start page
├── 00-Inbox/            quick capture
├── 01-Projects/         one note per project (goal, status, next actions, decisions)
├── 02-Areas/            ongoing responsibilities (health, learning, career, ...)
├── 03-Resources/        reference notes, <project>-<topic>.md
├── 04-People/           one note per person
├── 05-Journal/Daily/    YYYY-MM-DD.md, one log line per capture
├── 06-Archive/          finished or inactive notes (nothing is ever deleted)
├── _Memory/             facts about you, one per file, listed in index.md
├── _Templates/          project, person, daily, weekly review, note
└── .obsidian/           graph colors and daily-note settings
```
A captured reference note looks like this:
```markdown
---
type: resource
tags: [project/pipeline-v2, backfill, postgres]
created: 2026-12-05
---
# Pipeline v2: backfill job

Part of [[pipeline-v2]].

- Runs nightly at 02:00 UTC; replays rows where `loaded_at IS NULL`.
- Failures go to `ingest_dead_letter` and are retried the next night.
```
More in [`references/examples.md`](skills/digital-brain/references/examples.md).

## Scripts
The skill runs these for you; you can also run them yourself (paths are inside `skills/digital-brain/scripts/`).
```bash
python setup_vault.py --path ~/Brain --name Sam --role "Data engineer" \
  --goal "Ship v2" --project "Pipeline v2=Rebuild ingestion" --git   # build a vault (--dry-run to preview)
python check_vault.py --vault ~/Brain     # broken links, missing tags, suspected secrets, orphans; exit 1 on errors
python scan_project.py --source ~/code/app   # read-only import plan as JSON
python find_vault.py                      # where the skill will look
```
Setup never overwrites a file, so re-running it is safe. It refuses a non-empty folder that is not already a vault (`--allow-nonempty` to override), and it keeps an existing saved default vault unless you pass `--make-default`.

The saved vault path lives in `~/.claude/digital-brain.json`. Set `DIGITAL_BRAIN_CONFIG` to use another file. When Claude works inside a vault folder, that vault is used even if another one is saved.

## Update and uninstall
- **Plugin:** `claude plugin marketplace update digital-brain-skill`, then `claude plugin update digital-brain@digital-brain-skill` and restart Claude Code. Remove with `claude plugin uninstall digital-brain@digital-brain-skill`.
- **Manual copy:** replace or delete `~/.claude/skills/digital-brain`.
- Your vault is never touched by updating or uninstalling. Delete `~/.claude/digital-brain.json` to forget the saved path.

## Troubleshooting
- **"No vault found"**: run `python find_vault.py`; it shows the config file it reads. Open Claude inside the vault folder, or set the path again by running setup on the same folder (it skips every existing file).
- **`python` not found**: install Python 3.10+ from python.org; on Windows `py -3` also works.
- **The checker reports a broken link to an image**: the file must exist somewhere in the vault; attachments in any folder count.
- **Claude saved a note to the wrong vault**: Claude uses the vault you are working in first, then the saved default. Run `python find_vault.py` from that folder to see which one it picked.

## Privacy and security
Everything stays in local files. The scripts make no network requests and only call `git` on your own folders. The skill's rules forbid storing passwords, keys, tokens or ID numbers, and the checker flags common secret formats. Detection is best-effort, so review what you import. See [SECURITY.md](SECURITY.md) to report a problem privately.

## Contributing
Bug reports and pull requests are welcome; see [CONTRIBUTING.md](CONTRIBUTING.md). Tests: `python tests/smoke_test.py`. The `evals/` folder holds end-to-end cases for `claude plugin eval` (setup, capture, import). Changes are listed in [CHANGELOG.md](CHANGELOG.md).

## License
MIT, see [LICENSE](LICENSE).
