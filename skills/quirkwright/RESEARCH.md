# Research: quirkwright

Findings behind [SKILL.md](SKILL.md). Newest first.

## Search plan

1. Claude Code changelog and docs (code.claude.com/docs): Bash tool on Windows, PowerShell tool, `CLAUDE_CODE_GIT_BASH_PATH` and shell selection, Write/Edit escaping, Monitor and background tasks, plugin cache and `installed_plugins.json`.
2. Claude Code GitHub issues: labels `platform:windows`; search "heredoc backslash", "CRLF", "unicode escape Write", "MSYS".
3. Git for Windows release notes: MSYS path conversion, `core.longpaths`.
4. Python docs "What's new": UTF-8 mode (PEP 686) default status on Windows, which would retire the cp1252 rule.
5. Prior-art plugins for Windows agent hosts (an MSYS toolchain plugin covers path conversion in depth; link, do not copy).
6. Re-run every volatile claim's repro in `evergreen.json` on the current harness.

## R-002 · 2026-11-28 · prior art: relaunch wrapper
- kitaekatt's relaunch-kit (github.com/kitaekatt/plugins-kit, plugins/relaunch-kit, MIT) wraps `claude` in a `clauder` launcher: the session asks for a restart through an MCP tool, and on exit the launcher relaunches with `--resume <session id>` (or a fresh session with a hand-off prompt), keeping user flags, skipping non-terminal and `-p` runs, and stopping after four restarts inside 20 s. Linked as the prior art for a real host restart; nothing copied.

## R-001 · 2026-11-15 · harvest and prior art
- 45 lessons harvested from one owner's agent memory and skills; 22 eval cases written; bare baseline 14 fail, 3 pass, 5 not run.
- Prior art: no plugin covers the Claude Code tool-level quirks (heredoc, Write decoding, `$!`); an existing Windows toolchain plugin covers MSYS path conversion and is linked rather than duplicated.
- Python 3.15 is due to make UTF-8 mode the default (PEP 686); recheck L-006 on that release.

### R-20261219-1 · 2026-12-19 · QuoteBench: How Matched Scores Can Hide Command-Path Failures
- Summary: 56 tasks show agent Bash failures often come from serialization and reparsing after generation; escaping at the interpolation point fixes them. For quirkwright: supports pass-by-file and heredoc rules for shell quoting.
- Track: subject
- Sources: https://arxiv.org/abs/2608.13547
- Magnitude: minor
- Applied: none (note from the institutions backfill, technique-harvest candidates/inst-2026-backfill-b2-keepers.json)
