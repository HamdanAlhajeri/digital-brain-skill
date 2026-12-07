# Contributing

Thanks for helping. Bug reports, fixes and small focused improvements are all welcome.

## Ground rules
- **Standard library only.** The scripts must run on a fresh Python 3.10+ with nothing installed.
- **Never overwrite or delete user files.** `setup_vault.py` skips existing files; keep it that way.
- **Local only.** Nothing in the skill may send vault contents over the network.
- **Never store secrets.** If you touch `scripts/_patterns.py`, add a test case for the new pattern.
- **Keep `SKILL.md` short and concrete.** Claude reads all of it on every use; detail belongs in `references/`.
- **Windows, macOS and Linux.** Use `pathlib`, write files with `encoding="utf-8"` and `newline="\n"`.

## Setup and tests
```bash
git clone https://github.com/HamdanAlhajeri/digital-brain-skill
cd digital-brain-skill
python tests/smoke_test.py        # builds vaults in a temp folder; never touches your real vault
```
The test sets `DIGITAL_BRAIN_CONFIG` to a temp file, so your saved vault path is left alone.
If you have Claude Code, also run `claude plugin validate .`.

## Trying your change in Claude Code
```bash
claude --plugin-dir /path/to/digital-brain-skill
```
Then say "set up a digital brain in ~/BrainTest" and check the walk test at the end of `SKILL.md`.

## End-to-end evals
`evals/` has three cases that run Claude with the skill and grade the result: a fresh setup, setup plus a captured decision, and a project import that must skip a `.env` file. Each case builds its vault in the run's own folder.
```bash
DIGITAL_BRAIN_CONFIG=/tmp/eval-cfg.json claude plugin eval . --allow-tools Bash Write Edit --no-publish --runs 1
```
- Needs a logged-in Claude Code and a shell sandbox, so run it on macOS or Linux (on Windows the run refuses to grant Bash without one).
- Setting `DIGITAL_BRAIN_CONFIG` keeps the runs away from your own saved vault.
- Each run is a full Claude session billed to your account; `--runs 1 --ablation none` is the cheapest check.

## Pull requests
- One change per pull request, with a line in `CHANGELOG.md` under `## [Unreleased]`.
- CI (smoke test on Linux, macOS and Windows, plugin validation) must pass.
- Describe what you tested, including the operating system.

## Releasing (maintainer)
1. Move the `Unreleased` notes into a new version section in `CHANGELOG.md`.
2. Set the same version in `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` (the test checks they match).
3. Commit, then tag and push: `git tag v1.2.3 && git push origin v1.2.3`.
4. The release workflow runs the tests, builds `digital-brain-<version>.zip` and publishes the GitHub release with the changelog section as notes.
