# Changelog: quirkwright

Every change to [SKILL.md](SKILL.md) and its scripts, with the reason. Newest first. Findings are in [RESEARCH.md](RESEARCH.md), lessons in [LEARNINGS.md](LEARNINGS.md), runs in [TESTS.md](TESTS.md).

## C-021 · 2027-01-01 · 0.6.5 · Playwright without its browser: use the installed Edge
- [references/python-host.md](references/python-host.md): two rows. A missing Playwright browser is answered with `channel: 'msedge'`, and a Node module in a tool folder with `NODE_PATH`.
- because: a PDF report stopped on the missing browser; the installed Edge printed all 39 pages the same.

## C-020 · 2026-12-30 · 0.6.4 · MSYS_NO_PATHCONV for a whole call breaks /d/ paths
- [references/escapes.md](references/escapes.md): the variable also stops the conversion a `/d/...` argument needs.
- because: exported at the top of a call, it left seven folders empty, and the tests that followed reported on nothing.

## C-019 · 2026-12-29 · 0.6.3 · the null device counts as a terminal
- [references/processes.md](references/processes.md): `isatty()` is True for the empty input of a shell call, and `python -` never ends on it.
- because: it stopped three sessions for 2 to 10 minutes each. The guard is in pythonwright 0.4.0.

## C-018 · 2026-12-29 · 0.6.2 · lost arguments, ignored Ctrl+C, no wmic, exit codes of dependency checks
- [references/escapes.md](references/escapes.md): a line break in an argument for a `.cmd` file.
- [references/processes.md](references/processes.md): Ctrl+C that a child of the agent's Git Bash ignores, `wmic` gone, and what the exit codes of npm audit, dotnet and osv-scanner do not tell.
- because: each cost a test or gave a false "all is well" in the last week. In two public tools the exit code of an unreachable registry had passed for a clean result.

## C-017 · 2026-12-25 · 0.6.1 · a Git revision that Git Bash rewrites
- [references/escapes.md](references/escapes.md): `git show origin/main:.gitignore` is taken for a list of paths and changed on the way.
- because: L-004 `msys-path-conversion` named only arguments that start with a slash. Reading a manifest from `origin/main` failed with an error about an "ambiguous argument", which says nothing about paths.

## C-016 · 2026-12-25 · 0.6.0 · backslashes on the way into bash -c, and Git through a junction
- `qw.py check` names lines of Python and JavaScript that hand a command to `bash -c` as an argument (`bash-c-argument`), when it holds a doubled backslash or is not known there. Arguments kept in a variable of their own are not followed. The write hook prints the two ways round it. [references/escapes.md](references/escapes.md) has the row.
- [references/paths.md](references/paths.md): Git reads and writes through a junction (`add`, `ls-files -o`, `restore`, `checkout`, `reset --hard`).
- because: R-20261225-1. Nine of eleven commands with a backslash arrived changed, and nothing said so.

## C-015 · 2026-12-25 · 0.5.3 · slow imports and busy cores
- [references/python-host.md](references/python-host.md): an import that seems to hang on a busy drive, and maths libraries that take a thread per core on a busy CPU.
- because: both looked like a hang and cost most of an hour; the second was measured with 24 and with 4 threads.

## C-014 · 2026-12-23 · 0.5.2 · program paths, time limits and lost CRs
- [references/escapes.md](references/escapes.md): cmd.exe and a program path with forward slashes; the variable that hides programs in the current folder. The advice "forward slashes in paths" names both as exceptions, here and in rule 1.
- [references/processes.md](references/processes.md): a Python time limit ends only the first process. [references/eol-encoding.md](references/eol-encoding.md): `sed`, `awk` and `grep` of Git Bash drop every CR and then say that there was none.
- because: R-20261223-1. Four traps that cost work in one week: a tool that would not start, 150 GB held for two hours, two whole-file diffs, and a check that said the file was clean.

## C-013 · 2026-12-22 · 0.5.1 · the help explains every command
- `--help` explains `check`, `pid`, `wait` and `doctor`. A test fails when a command has no such line.
- because: `--help` is what an agent reads first, and it printed bare names there, so what a command does had to be guessed or read from the source.

## C-012 · 2026-12-22 · 0.5.0 · a quirk belongs to versions
- Rule 1 no longer says "no backslashes through a heredoc": Claude Code 2.1.340 passes them unchanged, 2.1.349 keeps written unicode escapes. Older versions keep the old advice. Rules 2, 3, 5 and 6 follow what changed upstream: no stdin instead of a hang, a deep folder that ends the session, installed plugins that load by themselves, four ways for the user to allow a blocked action.
- `qw.py doctor` names the Claude Code version it runs in (`CLAUDE_CODE_EXECPATH`; the VS Code extension carries its own) and which of six since-fixed quirks that version still has; `--claude-code VERSION` asks about another one. It also reported stdout as UTF-8 always, because it switched the encoding before reading it; now it names what Python chose.
- The heredoc warning hook is gone (it was off). `tests/test_qw.py` ran only part of its classes when started directly; its last lines are at the end now.
- because: R-20261222-1, R-20261222-2, R-20261222-3, L-018.

## C-011 · 2026-12-03 · 0.4.4 · python host traps
- [references/python-host.md](references/python-host.md): six Python failure classes the Windows host causes, with fixes; pointer line in SKILL.md.
- because: pythonwright tier 0 mining (33,544 Python tool calls); the owner chose to keep these rules in both plugins, each self-contained.

## C-010 · 2026-12-01 · 0.4.3 · ssh config macOS-only options
- `qw.py doctor` reports `ssh_config` (`--ssh-config PATH`, default `~/.ssh/config`): `UseKeychain` lines not covered by an earlier `IgnoreUnknown`, with a warning; [references/paths.md](references/paths.md) row. 1 test, 4 cases.
- because: harvest item d12-cwtfigo (DozenTwelve/CWTFIGO knowledge/sources/windows.md, MIT; idea only). Measured: Git Bash OpenSSH 10.3 and Windows OpenSSH 9.5 both exit 255 on such a config, 0 with the guard; doctor flagged 0 of 2 failing fixtures before, 2 of 2 after, 0 false flags.

## C-009 · 2026-11-30 · 0.4.2 · liveness probe and shared-file lock
- [references/processes.md](references/processes.md): `os.kill(pid, 0)` sends Ctrl+C on Windows (use OpenProcess + GetExitCodeProcess, `use_last_error=True`); parallel read-modify-write of a shared file loses rows (mkdir lock with owner token).
- because: harvest item co-dir-lock (career-ops-hq/career-ops lib/dir-lock.mjs, MIT; idea only); measured 42 of 80 rows lost in harvestwright before its lock.

## C-008 · 2026-11-27 · 0.4.1 · log event files
- The `agent-tooling` auto mode preset names ai-docs/log/ event files beside log.md, since everlast 0.8.0 writes the project log one file per event; AGENTS.md links ai-docs/log/.
- because: everlast 0.8.0 (a shared log.md made every pair of open PRs conflict).

## C-007 · 2026-11-22 · 0.4.0 · auto mode
- Rule 6 and [references/auto-mode.md](references/auto-mode.md): retry `no verdict (error)` once; a real denial covers the outcome; an agent never loosens auto mode itself; categories mapped to presets.
- `qw.py automode list|plan|apply|revert`: presets in `scripts/automode_presets.json` (two opt-in: `others-repos`, `publish`), values from `QUIRKWRIGHT_HOME/automode.json` or `--set`, dry run without `--apply`, backup before writing, rules tagged `[qw:<preset>]` so `revert` removes them and reruns update in place. 4 tests.
- because: L-016, L-017.

## C-006 · 2026-11-22 · 0.3.0 · hidden-run
- `qw.py hidden-run [--timeout S] [--log F] -- <cmd>`: runs a command on a fresh Win32 desktop (CreateDesktopW, STARTUPINFO.lpDesktop) inside a kill-on-close job object; reports exit code, windows seen and whether the child took the foreground. Rule 2 and processes.md point game and window tests at it.
- because: harvest of a Reddit game-dev post (r/ClaudeAI 1y2w5yy) whose tests ran on a hidden desktop; measured here: a Tk window with focus_force took the foreground on the default desktop, never on the hidden one. Store Notepad shows no window there (noted).

## C-005 · 2026-11-21 · 0.2.2 · reload rule marked volatile
- Rule 5 tells agents to re-test the remote `/reload-plugins` limit before asserting it; two verify-at-use claims (Claude Code 2.1.281, recheck 30 days) in evergreen.json.
- because: L-015 can go stale with any Claude Code release.

## C-004 · 2026-11-21 · 0.2.2 · reload advice
- Rule 5 and a plugins-and-panel row: skill edits load live or via user-typed `/reload-skills`; plugin changes need user-typed `/reload-plugins`; new session only for hooks, MCP, settings or CLAUDE.md the reload missed; no desktop app restart. Over Remote Control `/reload-plugins` is unavailable: plugin changes need a fresh session there.
- because: L-014, L-015.

## C-003 · 2026-11-15 · 0.2.1 · two hooks on
- `hooks/hooks.json` ships the kill guard (blocks kill by image name) and the byte check on Write/Edit (warns only). The heredoc warning stays off in `hooks.example.json`.
- because: the owner agreed to these two hooks and declined the heredoc one.

## C-002 · 2026-11-15 · 0.2.0 · first public release
- Renamed from the working name hostwright (an active project owns that name); `qw.py`, `QUIRKWRIGHT_HOME`.
- `qw.py pid` matches Git Bash's quoted exe command lines (`"...sleep.exe" 60` matches `sleep 60`).
- Leak test covers every tracked file; working notes moved to the private sidecar. README, SECURITY.md, LICENSE, marketplace.json.
- because: step F eval proc-msys-pid found no match for a Git Bash process; going public.

## C-001 · 2026-11-15 · 0.1.0 · created
- Hub SKILL.md with eight rules, six references loaded on demand, `scripts/qw.py` (check, pid, wait, doctor), hooks shipped off, leak test.
- because: L-001 to L-012 (harvest plus bare-model baseline); rules whose baseline case passed bare were dropped (see LEARNINGS).
