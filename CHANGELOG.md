# Changelog

All notable changes to this project are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and versions follow
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.0.0] - 2026-12-07

First stable release.

### Added
- Claude Code plugin and marketplace manifests: install with `/plugin marketplace add HamdanAlhajeri/digital-brain-skill`, then `/plugin install digital-brain@digital-brain-skill`.
- `digital-brain-<version>.zip` on every GitHub release, for uploading the skill in Claude apps (built by `tools/build_zip.py`).
- `scripts/find_vault.py`: prints where the vault is (saved path, or the current folder), so the skill never guesses.
- `DIGITAL_BRAIN_CONFIG` environment variable to keep the saved vault path somewhere other than `~/.claude/digital-brain.json`.
- `setup_vault.py --make-default` and `--allow-nonempty`.
- Guardrails, a walk test and worked examples in the skill instructions.
- End-to-end eval cases in `evals/` for `claude plugin eval`: setup, setup plus capture, and an import that must skip `.env`.
- Contributing guide, security policy, issue and pull request templates, release workflow.

### Changed
- Setup no longer replaces a saved vault path that points to another existing vault; it reports `default_unchanged` instead (use `--make-default` to switch).
- Setup refuses a non-empty folder that is not a vault or an Obsidian vault, so it cannot scatter folders into, say, your Documents folder by accident.
- Leaving out the name gives "My Digital Brain" and a *(fill in)* name, not "My's Digital Brain".
- The project scan skips `node_modules`, virtual environments, caches and symlinked folders without walking into them, so large repositories scan quickly.
- When the current folder is inside a vault, that vault is used before the saved default, so Claude never writes to a different vault than the one you are working in.
- `--git` keeps the vault's LF line endings and no longer prints a git warning per file on Windows.
- CI tests Python 3.10, 3.12 and 3.13 on Linux, macOS and Windows, and validates the plugin manifests.

### Fixed
- The vault checker accepted no attachments: `![[diagram.png]]` and `[[paper.pdf]]` were reported as broken links. They are valid when the file exists.
- Links to notes moved to `06-Archive/` were reported as broken.
- Notes saved with a UTF-8 byte order mark were reported as missing frontmatter.
- A malformed `~/.claude/digital-brain.json` crashed the scripts; it is now treated as "no saved vault".

## [0.1.0] - 2026-12-05

### Added
- The `digital-brain` skill: one-question setup of an Obsidian vault (PARA folders, `CLAUDE.md` rules, `_Memory`, templates, graph colored by folder), tagged and linked capture, read-only project import.
- `setup_vault.py`, `check_vault.py` (broken links, missing tags, suspected secrets, orphans) and `scan_project.py` (import plan that skips keys, `.env` and credentials).
- Smoke test and cross-platform CI.

[1.0.0]: https://github.com/HamdanAlhajeri/digital-brain-skill/releases/tag/v1.0.0
[0.1.0]: https://github.com/HamdanAlhajeri/digital-brain-skill/tree/6cdd800
