# Security policy

## What this skill does with your data
- Everything stays in local files: the vault folder you choose and `~/.claude/digital-brain.json` (or the file named by `DIGITAL_BRAIN_CONFIG`), which holds only the vault path.
- The scripts make no network requests. The only external program they call is `git`, and only on your own folders.
- `scan_project.py` only reads the project folder and never prints file contents. It lists files with sensitive names or suspected secrets under `skipped_do_not_import`, and the skill tells Claude never to open or summarize those.
- Secret detection (`scripts/_patterns.py`) is best-effort. A clean result does not prove a note holds no secrets. Review what you import.

## Supported versions
The latest release gets fixes. Older versions do not.

## Reporting a vulnerability
Please report it privately, not in a public issue: on GitHub, open the repository's **Security** tab and choose **Report a vulnerability**. Include the version, your operating system and the steps to reproduce. If that option is not shown, open an issue that only asks for a private contact, without the details.

Examples of what counts: a way to make the skill send vault contents somewhere, overwrite or delete user files, write outside the chosen vault, or store a secret it should have caught. You should get a first answer within a week.
