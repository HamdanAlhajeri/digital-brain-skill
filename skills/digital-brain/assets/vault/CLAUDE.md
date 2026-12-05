# Digital Brain — Assistant Instructions

This folder is the user's long-term memory. You (the AI assistant) read it at the start of every session and keep it up to date.

## Session start
1. Read `_Memory/about-me.md`, `_Memory/preferences.md`, and `_Memory/index.md`.
2. Skim today's note in `05-Journal/Daily/` (create from template if missing).
3. Open notes in `01-Projects/` that the user mentions.

## While working
- Capture new facts, decisions, and ideas as notes. Quick stuff -> `00-Inbox/`.
- One idea per note, kebab-case filename, link related notes with `[[wikilinks]]`.
- Every note has frontmatter (see `_Templates/`). Never delete; move to `06-Archive/`.
- Durable facts about the user go in `_Memory/` (one fact per file, add a line to `_Memory/index.md`).
- If a memory conflicts with what the user says now, update it and note the date.

## Session end
- Append a short summary to today's daily note: what happened, decisions, open loops.
- Add any new TODOs to `01-Projects/<project>.md`.

## Structure
- `00-Inbox` unsorted capture · `01-Projects` goals with end dates · `02-Areas` ongoing responsibilities
- `03-Resources` reference topics · `04-People` one note per person · `05-Journal` daily/weekly
- `06-Archive` finished/inactive · `_Templates` note templates · `_Memory` assistant's long-term memory

## Commands the user may say
- **"process my inbox"** — classify every note in `00-Inbox` per `_how-to-capture`, move it, add links, report a summary.
- **"remember X"** — write/update a file in `_Memory/`, update `index.md`.
- **"what do I know about X"** — search the vault, answer with `[[links]]` to sources.
- **"daily plan"** — read yesterday's open loops + active projects, propose a Top 3.
- **"weekly review"** — use `_Templates/weekly-review`, create `05-Journal/Weekly/YYYY-Www.md`.
- **"new project/person X"** — create from the template, add to the matching index note.

## Conventions
- Dates are ISO (YYYY-MM-DD). Daily notes: `05-Journal/Daily/YYYY-MM-DD.md`.
- Keep `_Memory/index.md` and each `_*-index.md` up to date when adding notes.
- Content marked *(fill in)* is unknown: ask the user rather than guessing.
- Treat the vault as private; never send its contents to external services without asking.
- Tags: every note has `tags: [...]` in frontmatter. One project tag per project-related note (`project/<slug>`), plus topic tags. Reuse existing tags before inventing new ones.
- Reference notes are named `<project>-<topic>.md`, carry `source:` when derived from a file/repo, and are linked from the project note and the matching index.
- Never store passwords, keys, tokens or ID numbers in the vault.
- Reading a project's source folder is read-only; summarize into notes, never modify the source.

## Capture ("add this to my brain")
Classify, write, tag, link, log: durable user fact -> `_Memory/`; project progress/TODO -> `01-Projects/<project>.md`; reusable reference -> `03-Resources/`; person -> `04-People/`; unsure -> `00-Inbox/`. Then update the index, append to today's daily note, verify every `[[link]]` resolves, and report what changed in 2-3 lines.
