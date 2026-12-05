# Vault conventions

## Folders (PARA)
`00-Inbox` unsorted capture · `01-Projects` goals with an end · `02-Areas` ongoing responsibilities · `03-Resources` reference · `04-People` one note per person · `05-Journal/Daily|Weekly` · `06-Archive` finished · `_Templates` · `_Memory` the assistant's long-term memory (one fact per file, listed in `_Memory/index.md`).

## Tags
- `project/<slug>` — every note belonging to a project (makes a hub in the graph).
- Kind: `project-note`, `person`, `memory`, `index`, `hub`, `meta`, `journal/daily`, `journal/weekly`, `area/<name>`.
- Topic tags are free but reused (`simulation`, `python`, `research`...).

## Naming
kebab-case. Reference notes: `<project-slug>-<topic>.md`. Daily: `YYYY-MM-DD.md`. Weekly: `YYYY-Www.md`. Indexes start with `_`.

## Note frontmatter
```
---
type: resource
tags: [project/<slug>, topic]
created: YYYY-MM-DD
source: <path or URL, optional>
---
```

## Graph
`.obsidian/graph.json` colors by folder, hides templates/orphans, shows tags. Change it in Obsidian's graph settings; the skill never needs to.
