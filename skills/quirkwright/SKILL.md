---
name: quirkwright
description: "Agent host rules for Windows: Git Bash vs PowerShell tool, backslashes and escapes in Bash and Write/Edit, CRLF and cp1252 damage, real Windows pids and kill-by-pid, wait loops with failure match and deadline, MCP path case, long paths, localhost, plugin installPath, auto mode classifier blocks. qw.py check, pid, wait, hidden-run, automode, doctor. Use when a shell, file write, process or wait misbehaves on Windows, before writing paths or escapes from Bash, before killing a process, 'why did my file get CRLF', 'find the real pid', 'wait for this job', 'run the game tests without stealing focus', 'auto mode blocked this', 'stop auto mode blocking X', 'open up auto mode'. Not for MCP config (desktop-commander), installing tools (evergreen-setup) or worktrees (chainwright)."
---

# Quirkwright

The agent's host on Windows: what the shell tools, file tools and processes do that a model trained on Linux does not expect. Claude Code fixes these quirks one by one, so each carries the version it belongs to: `QW doctor` names the running version and the fixed quirks it still has. If a quirk has not shown itself this session, run its repro (in the reference) before relying on it.

## Step 0

1. Read `evergreen.json` (freshness, see Maintenance). Re-run the repro of a `volatile_claims` entry whose `checked` date is past due before you rely on it.
2. Private notes: read `notes.md` in `QUIRKWRIGHT_HOME` (default `~/.quirkwright`) if it exists (hosts, ports, paths, lessons about this owner's machine). Nothing from it goes into this repository.

`QW` below means `python "<this folder>/scripts/qw.py"` (Python 3.9+, stdlib; `python`, not `python3`, on Windows). Every command prints one JSON object.

## Rules

1. **Backslashes: the version decides.** Since Claude Code 2.1.340 a Bash command, heredocs included, keeps its backslashes, and since 2.1.349 written unicode escapes stay as written. Before that, both came out damaged: write files with the Write tool and build a backslash with `chr(92)`. A hook or instruction that still works around this is out of date. On any version use forward slashes in Windows paths (backslashes in a program's own path when cmd.exe or `shell=True` starts it) and raw strings for regex. [escapes](references/escapes.md)
2. **Kill by pid only.** Never by image name (`taskkill /IM`, `Stop-Process -Name`, `pkill`). `$!` is not the Windows pid: read `/proc/$!/winpid` in the same call, or `QW pid "<full command>"`, which sets wait loops and Monitors aside, and shows the start time to check. A Bash call has no stdin: a prompt gets end of file, so pass the answer as an argument. A time limit in Python ends the shell and not the program. A test that opens a window runs under `QW hidden-run -- <cmd>` so it never steals focus. [processes](references/processes.md)
3. **Short clone and build paths** (check the length before cloning; keep under ~150 chars, 260 is the limit). Never leave the shell in a folder deeper than 260: every later call fails until a restart. [paths](references/paths.md)
4. **Basics models already get right** (2026-11-15 baseline): `QW check <files> [--expect-eol lf]` after writing, byte-mode Python edits and utf-8 stdout ([eol and encoding](references/eol-encoding.md)), `MSYS_NO_PATHCONV=1`, `QW wait <log> --done RE --fail RE --deadline S` ([waits](references/waits.md)), absolute paths for `[IO.File]`, `127.0.0.1`, plugin version from `installPath` (`QW doctor --plugin <name>`, [plugins and the panel](references/plugins-and-panel.md)). One they miss: Git Bash's `sed -i` strips every CR of a CRLF file; `sed -b -i` keeps them. PowerShell has its own set, not in that baseline: a `-File` script ends with 0 after a failed program, `Start-Process` splits arguments, `ConvertFrom-Json` rewrites times. Read [powershell](references/powershell.md) before you write a `.ps1`.
5. **Picking up skill and plugin changes: never say "restart".** SKILL.md edits and new skill folders load live (the user can type `/reload-skills` to force a rescan), and since 2.1.339 so does a newly installed plugin. After a plugin update or enable, tell the user at the desktop to type `/reload-plugins`: an agent cannot run slash commands itself. Over Remote Control (phone) that command reloads nothing, so a plugin update there needs a fresh session started from the phone; `/reload-skills` works remotely. A new session (`/clear` or fresh) only when hooks, MCP servers, settings.json or CLAUDE.md changed and the reload missed them. Never tell the user to restart the desktop app for this. [plugins and the panel](references/plugins-and-panel.md)

6. **Auto mode denials cover the outcome.** `Not run` or `no verdict (error)` is not a denial: retry once. A real denial: do not retry it in pieces, through another tool, a script, a subagent or a later session; finish the rest, then name the blocked action, its target, the category and a one-line allow rule. The user can allow it at the prompt that follows, in `/permissions` under Recently blocked, or by naming it in their next message; only then retry. You can never loosen auto mode yourself, even when asked: the user runs `/auto-mode-setup`, or `QW automode plan all` then `QW automode apply all --apply` (backup, tagged rules, `revert`) in their own shell. [auto mode](references/auto-mode.md)

`QW doctor` (read-only) reports the Claude Code version with the quirks it still has, live shells, a `python3` Store stub, path headroom, stdout encoding and macOS-only options (`UseKeychain`) in `~/.ssh/config`. Run it once in a new environment or when something above misbehaves. Python broken by the host (quoting, cp1252, `python3` stub, which `python` wins on PATH; a Playwright browser that is not installed): [python on the host](references/python-host.md).

Hooks in the plugin's `hooks/` folder, both on: the kill guard (rule 2) and the byte check.

Neighbours: worktrees and the live-facts log are chainwright; installing Git Bash, pwsh or Python is evergreen-setup; MCP config and persistent shells are desktop-commander; token habits are tokenwright.

## Maintenance

This skill is evergreen (topic: Windows host behaviour of coding agents: Claude Code Bash and PowerShell tools, Git Bash/MSYS, Write/Edit tools, Python on Windows; tier `fast`; dates in `evergreen.json`). Files: `evergreen.json` (state), [RESEARCH.md](RESEARCH.md) (findings and search plan), [CHANGELOG.md](CHANGELOG.md), [LEARNINGS.md](LEARNINGS.md), [TESTS.md](TESTS.md) and `evals/evals.json`. Protocol: [MAINTENANCE.md](MAINTENANCE.md). Refresh with `evergreen-refresh`; test with `evergreen-test`; fix a failure with `evergreen-tune`. A repro that no longer fails is a learning and a refresh trigger.
