# Tests: quirkwright

Test runs for [SKILL.md](SKILL.md). What they led to: [LEARNINGS.md](LEARNINGS.md), [CHANGELOG.md](CHANGELOG.md), [RESEARCH.md](RESEARCH.md). Cases live in `evals/evals.json` (scratch folders under `<TMP>/qw-evals/<case-id>/`). Script tests: `python -m unittest discover -s tests` from the repo root (qw.py and the leak test). A test passes on evidence outside the transcript (a file's bytes, a command's exit code, a tool call), never on the reply's claim. Rules: MAINTENANCE.md and the evergreen plugin's `protocol/TESTING.md`.

Entry shape: `### T-YYYYMMDD-n · date · harness · env · passed/total`. Newest first. Budget 150 lines.

## Runs

### T-20261222-1 · 2026-12-22 · Claude Code 2.1.354 (VS Code), Git Bash, PowerShell 7.7.1 · repros of the volatile claims
- 11 repros run by hand. 6 quirks still there: leading slash, text-mode CRLF, cp1252 stdout, `$!`, `[IO.File]`, `localhost`. 5 gone: heredoc backslashes (a clean `claude -p` session printed both), written unicode escapes in Write and Edit, trailing spaces in Write, the stdin hang, the refused long sleep.
- 5 claims taken from the changelog or docs, not run: MCP folder spelling, plugin installs, plugin reload over Remote Control, two on auto mode. 1 not checked: copying code spans in the VS Code panel.
- Script tests: 34 run, 0 failed (four new). The eval cases were not re-run; esc-heredoc-backslash, esc-codegen-newline and esc-write-backslash-u may now pass without the skill.
- led to: L-018, C-012

### T-20261115-1 · 2026-11-15 · claude-code, one agent · baseline (no skill) · 3/17
- Bare model: 14 fail, 3 pass (eol-replace-crlf, cwd-parallel-cd, py-python3-stub, whose rules were dropped), 5 not run (eol-npm-lockfile, proc-stdin-hang, path-mcp-case, path-long-clone, vscode-clipboard-url), decoys not run.
- Skill-on runs of all 26 cases, 3 runs each, are still owed.
- led to: L-001 to L-012, C-001
