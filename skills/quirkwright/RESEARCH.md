# Research: quirkwright

Findings behind [SKILL.md](SKILL.md). Newest first. Changes are in [CHANGELOG.md](CHANGELOG.md), lessons in [LEARNINGS.md](LEARNINGS.md), runs in [TESTS.md](TESTS.md).

## Search plan

Subject:

1. Git for Windows release notes: MSYS path conversion, `core.longpaths`.
2. Python docs "What's new"; which Python the machines run (3.15 retires the cp1252 rule).

Tooling:

1. The Claude Code changelog since `last_checked`, read for: windows, git bash, powershell, backslash, heredoc, line ending, sleep, Monitor, stdin, plugin, reload, auto mode. It answers most of this unit.
2. Its docs: tools-reference (Bash and PowerShell behaviour), auto-mode-config, plugins/cli-reference.
3. Its issues with the label `platform:windows`, newest first.

Practice:

1. Plugins for Windows agent hosts (an MSYS toolchain plugin covers path conversion in depth; link, do not copy).

Testing:

1. Re-run every due repro in `evergreen.json` on the running version (`qw.py doctor` names it). A repro that no longer fails: find the version that fixed it, then add it to `FIXED_IN` in `scripts/qw.py`.

## Findings

### R-20261225-1 · 2026-12-25 · How FreeHand runs Git Bash, and what a junction does to Git

- Source: https://github.com/microsoft/FreeHand at 0971815 (MIT), src/freehand/runtime/osutil.py (bash_argv, find_bash, popen) and safepath.py.
- It never passes the command as an argument on Windows: the command travels in an environment variable, or in a file above 30,000 characters, and bash evaluates it. Reproduced: with `bash -c` and `-lc` 9 of 11 commands with a backslash arrived changed, through stdin, a script file or a variable none did (Git for Windows 2.55, both bash.exe files).
- Also there and known here already: a job object entered while the program is suspended, a lock far behind the end of the file, a retried replace, the WSL launcher that is also called bash.exe.
- Junctions, measured on Git for Windows 2.55: `restore .`, `checkout -- .` and `reset --hard` wrote through one, `add -A` took in the files behind it.
- Applied: C-016

### R-20261223-2 · 2026-12-23 · Four things that work on Linux and fail in a Windows test run
- Summary: opencode, a coding agent in TypeScript, keeps a list of what failed only on its Windows CI: a rename onto a file that another process held open, a shutdown handler that never ran, a port that was taken again when a test bound it to prove that the server was gone, and a temporary folder named `RUNNER~1`. All four were tried here with Python and Node and hold. One goes further: a bind on `0.0.0.0` succeeds beside a server on `127.0.0.1`, so a trial bind is wrong in both directions.
- Track: subject
- Sources: https://github.com/anomalyco/opencode at 0ba8cb0 (MIT), `.opencode/skills/unit-tests/SKILL.md`, Windows-only failures; own runs
- Magnitude: 0.2
- Applied: [references/paths.md](references/paths.md), [references/processes.md](references/processes.md)

### R-20261223-1 · 2026-12-23 · Four quirks of the shells under the Bash tool, measured
- Program paths, 15 ways to name a program, each with and without `NoDefaultCurrentDirectoryInExePath`: through cmd.exe a relative path with `/` fails either way, bare or with `./`; backslashes, double quotes and a full path with `/` work. With the variable set, a bare `run.cmd` fails through cmd.exe and without a shell, and so does `venv/Scripts/python.exe` without a shell; `./` or `.\` helps. The variable is set in the shells of the VS Code extension 2.1.354 and in no process started outside. In the transcripts of 45 days three sessions ran into this in ordinary work: `cmd //c start.cmd`, a batch file that calls `run.cmd` by its bare name, and a test command that starts with `../`.
- npm runs a script as `cmd /d /s /c "..."`, which takes off the quotes when the script starts with one: `"venv/Scripts/python.exe" one.py` fails, with `call` before it or after another command it works.
- Time limit of 2 s on a program of 12 s, twelve ways to start it, Python 3.14 on Windows: `subprocess.run` came back after 12.1 s where output was captured through a shell, npm or a program's child, and after 2.0 s with the program still running where it was not. Ended in time: a program started from a list that starts no others, `py`, a venv's python. `taskkill /T` right after the limit ended all but a program whose parent had ended (12.2 s); a job object ended all twelve in 2.0 to 2.1 s. On Linux the call is back in time, and the program goes on all the same.
- `timeout` of Git Bash (coreutils 8.32): eight forms end the whole tree, `-s KILL` leaves the child running.
- CR: 3 of 3 lost with `sed`, `sed -i`, `awk`, `grep`; kept with `sed -b`, `awk -v BINMODE=3`, `grep -U`, `perl -pi`, `cat`, `head`, `sort`, `tr`, `cut`, `uniq`. In 45 days of transcripts `sed -i` was called 4,884 times, 9 times with `-b`; about 4% of the files it named are CRLF or mixed in git.
- Track: subject
- Sources: own runs, Windows 11 26300, Git for Windows 2.55, Python 3.14.6; https://github.com/anthropics/claude-code/issues/69227
- Magnitude: 0.3
- Applied: C-014

### R-20261222-1 · 2026-12-22 · Claude Code fixed six Windows quirks between 2.1.339 and 2.1.349
- Summary: Bash passes backslashes unchanged (2.1.340, 2026-12-08); Bash refuses commands whose backslashes a hook doubled (2.1.341); written unicode escapes stay as written in files, edits and commands (2.1.349, 2026-12-16); a long `sleep` runs and moves to the background at its time limit (2.1.349); open sessions load a newly installed plugin by themselves (2.1.339); Edit keeps mixed line ends (2.1.339); MCP servers no longer depend on how the folder is spelt (2.1.346). Also: long commands are no longer cut short (2.1.335 to 2.1.337, 2.1.354), and stopping a command stops the programs it started (2.1.336 to 2.1.352).
- Track: tooling
- Sources: https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md (2.1.281 to 2.1.355 read for Windows, shells, plugins, waiting and auto mode); own runs on 2.1.354: heredoc, Write, Edit, `sleep 130`
- Magnitude: 0.6 (rule 1 was wrong on current versions)
- Applied: C-012

### R-20261222-2 · 2026-12-22 · What still holds on 2.1.354, and two notes that were wrong
- Summary: re-ran the repros of [references](references/escapes.md). Still there: leading-slash rewriting, CRLF from Python text mode, cp1252 stdout, the MSYS pid in `$!`, `[IO.File]` against the start folder, `localhost` (2,030 to 2,070 ms per connection from Python and PowerShell; `curl` is not slowed). Wrong here: a call that reads stdin does not hang, it gets end of file at once; the Write tool keeps trailing spaces. New and open: a shell left in a folder deeper than 260 characters makes every later call fail (issue 111681).
- Track: subject
- Sources: own runs, Windows 11 26300, Git Bash, PowerShell 7.7.1, Python 3.14.6; https://github.com/anthropics/claude-code/issues/111681
- Magnitude: 0.3
- Applied: C-012

### R-20261222-3 · 2026-12-22 · Auto mode gives the user four ways to allow a blocked action
- Summary: a prompt after a block (2.1.347), `/permissions` under Recently blocked, naming the action and its target in the next message, and `/auto-mode-setup`, which drafts `autoMode.environment` and rules from recent sessions. The classifier reads `autoMode` from user settings only, may not count CLAUDE.md or memory as approval, and a `hard_deny` rule holds against the user's words. `/reload-plugins` over Remote Control is documented as unavailable.
- Track: tooling
- Sources: https://code.claude.com/docs/en/auto-mode-config (Review denials); https://code.claude.com/docs/en/plugins/cli-reference (reload-plugins)
- Magnitude: 0.3
- Applied: C-012

### R-20261222-4 · 2026-12-22 · Python 3.15 is out and uses UTF-8 by default
- Summary: 3.15.0 came out on 2026-10-09 (3.15.3 on 2026-12-08) with PEP 686: files and standard streams are UTF-8 unless told otherwise. The cp1252 rule now ends with 3.14, which most machines still run. Text mode still writes CRLF on Windows.
- Track: subject
- Sources: https://docs.python.org/3.15/whatsnew/3.15.html; https://endoflife.date/python
- Magnitude: 0.2
- Applied: C-012 (references/eol-encoding.md, python-host.md)

## R-002 · 2026-11-28 · prior art: relaunch wrapper
- kitaekatt's relaunch-kit (github.com/kitaekatt/plugins-kit, plugins/relaunch-kit, MIT) wraps `claude` in a `clauder` launcher: the session asks for a restart through an MCP tool, and on exit the launcher relaunches with `--resume <session id>` (or a fresh session with a hand-off prompt), keeping user flags, skipping non-terminal and `-p` runs, and stopping after four restarts inside 20 s. Linked as the prior art for a real host restart; nothing copied.

## R-001 · 2026-11-15 · harvest and prior art
- 45 lessons harvested from one owner's agent memory and skills; 22 eval cases written; bare baseline 14 fail, 3 pass, 5 not run.
- Prior art: no plugin covers the Claude Code tool-level quirks (heredoc, Write decoding, `$!`); an existing Windows toolchain plugin covers MSYS path conversion and is linked rather than duplicated.
- Python 3.15 was due to make UTF-8 mode the default (PEP 686); see R-20261222-4.

### R-20261219-1 · 2026-12-19 · QuoteBench: How Matched Scores Can Hide Command-Path Failures
- Summary: 56 tasks show agent Bash failures often come from serialization and reparsing after generation; escaping at the interpolation point fixes them. For quirkwright: supports pass-by-file and heredoc rules for shell quoting.
- Track: subject
- Sources: https://arxiv.org/abs/2608.13547
- Magnitude: minor
- Applied: none (note from the institutions backfill, technique-harvest candidates/inst-2026-backfill-b2-keepers.json)
