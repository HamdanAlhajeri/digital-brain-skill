# Worked examples

Fictional user: Sam, a data engineer. Vault at `~/Brain`. Use these as the target shape and length.

## 1. Setup

**User:** "Set up a digital brain for me."

**Claude** asks one question set (defaults pre-selected): location `~/Brain`, name `Sam`, role `Data engineer`, goals `Ship the v2 pipeline`, projects `Pipeline v2 = Rebuild ingestion`.

```
python <skill-dir>/scripts/setup_vault.py --path ~/Brain --name Sam --role "Data engineer" \
  --goal "Ship the v2 pipeline" --project "Pipeline v2=Rebuild ingestion" --git
```

**Claude reports:**
> Created `~/Brain` (34 files): Inbox, Projects, Areas, Resources, People, Journal, Archive, plus `_Memory` and `CLAUDE.md`. Open it in Obsidian with *Open folder as vault*, then press `Ctrl+G` for the graph. Want me to import an existing project next?

## 2. Capture a decision

**User:** "Save this: we're using Postgres, not Kafka, for ingestion in Pipeline v2. Throughput is under 200 msgs/s and the team already runs Postgres."

**Claude** (1) greps the vault for "ingestion" and finds `01-Projects/pipeline-v2.md`; (2) adds a dated line there instead of creating a new note, because it is a project decision, not a reference; (3) logs it in today's daily note; (4) runs `check_vault.py`.

`01-Projects/pipeline-v2.md`, under "Notes & decisions":
```markdown
- 2026-12-05: Use Postgres, not Kafka, for ingestion. Why: under 200 msgs/s, team already runs Postgres, one less system to operate.
```

`05-Journal/Daily/2026-12-05.md`, under "Log":
```markdown
- Decided Postgres over Kafka for [[pipeline-v2]] ingestion.
```

**Claude reports:**
> Added the decision to [[pipeline-v2]] and today's log. Checker: 0 errors.

If the fact had been durable and about Sam himself ("I prefer tabs"), it would go in `_Memory/preferences.md` instead, with one line added to `_Memory/index.md` only if it is a new file.

## 3. Capture a reference note

**User:** "Remember how our backfill job works."  *(after explaining it)*

`03-Resources/pipeline-v2-backfill.md` (short, linked, tagged):
```markdown
---
type: resource
tags: [project/pipeline-v2, backfill, postgres]
created: 2026-12-05
---
# Pipeline v2: backfill job

Part of [[pipeline-v2]].

- Runs nightly at 02:00 UTC; replays rows where `loaded_at IS NULL`.
- Batches of 5,000, max 4 workers; each batch is one transaction.
- Failures go to `ingest_dead_letter` and are retried once the next night.
- Known gap: no alert when the dead-letter table grows.
```
Also: add `- [[pipeline-v2-backfill]]` to the project note's Reference section and a line to `03-Resources/_resources-index.md`, so the checker sees no orphan.

## 4. Import an existing project

**User:** "Add my project ~/code/etl-tools to the brain."

```
python <skill-dir>/scripts/scan_project.py --source ~/code/etl-tools
```
Abridged result:
```json
{
  "slug": "etl-tools",
  "docs_to_summarize": [{"file": "README.md", "priority": true}, {"file": "docs/design.md", "priority": true}],
  "skipped_do_not_import": [
    {"file": ".env", "reason": "sensitive file name"},
    {"file": "docs/runbook.md", "reason": "suspected secret: password/secret assignment"}
  ],
  "languages": {"Python": 41, "Shell": 3}
}
```

**Claude shows the plan:**
> Will create `etl-tools` plus notes for README and `docs/design.md`. Skipping `.env` and `docs/runbook.md` (looks like it contains a password). OK?

After a yes, `01-Projects/etl-tools.md` gets outcome, status and next actions, and `03-Resources/etl-tools-design.md` gets a short summary:
```markdown
---
type: resource
tags: [project/etl-tools, python, design]
created: 2026-12-05
source: ~/code/etl-tools/docs/design.md
---
# etl-tools: design

Part of [[etl-tools]].

- Extractors are plugins registered by entry point; each returns an iterator of dicts.
- Loaders batch to 1,000 rows and are idempotent on `(source, id)`.
- Config is YAML, one file per environment; no secrets in the repo.
```

**Claude reports:**
> Added 3 notes (project + README + design), linked and tagged. Skipped 2 files (listed above). Source folder unchanged. Checker: 0 errors.

## What good looks like
- A decision goes into the existing project note, not a new file.
- A reference note is under about 60 lines and links to its project and its `source:`.
- Skipped files are named in the report and never summarized.
- Every report is a few lines and says what changed.
