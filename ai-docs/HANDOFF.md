# HANDOFF: quirkwright

Status: 0.5.2 (2026-12-23). One public plugin: a skill, `qw.py`, two hooks (kill guard, byte check). Wiki: 10 pages.

## State
- Refreshed 2026-12-22 against Claude Code 2.1.354. Six quirks the plugin was built on are fixed upstream; each rule now names its versions, and `qw.py doctor` tells which still apply. Next check: `skills/quirkwright/evergreen.json`.
- Tests: `python -m unittest discover -s tests` with QUIRKWRIGHT_HOME pointing at the private sidecar (the leak test then uses the full term list).
- 0.5.2 (2026-12-23) adds five rows: program paths for cmd.exe, programs in the current folder, Python time limits, and the CR that Git Bash's `sed`, `awk` and `grep` drop. The time limit row points to pythonwright's `run_limited`.
- Owner-specific notes live in the sidecar, not here.

## Next
1. Re-run the eval baseline: three escape cases may pass without the skill now, which would make rule 1 a candidate for trimming.
2. Not checked since the VS Code chat was rebuilt: whether code spans can be copied.
3. Watch anthropics/claude-code#111681 (a shell left in a folder deeper than 260 characters ends the session).
