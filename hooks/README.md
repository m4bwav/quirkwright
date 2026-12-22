# quirkwright hooks

The plugin ships `hooks.json` with two hooks on: the kill guard and the byte check.

| Mode | Event | Does |
|---|---|---|
| `guards.py kill` | PreToolUse, Bash and PowerShell | Blocks `taskkill /IM`, `Stop-Process -Name`, `pkill`/`killall` aimed at python or node, and points to `qw.py pid`. |
| `guards.py check` | PostToolUse, Write and Edit | Runs `qw.py check` on the written file and reports CR, control bytes, BOM, half-decoded escapes. Never blocks. |

Up to 0.4.4 there was a third one, off by default, that warned about backslashes in a heredoc. Claude Code 2.1.340 fixed the cause, so it is gone; an old `hooks.json` that still calls it gets no output. To turn a hook off, remove its entry from `hooks.json`. Tests: `tests/test_hooks.py`.
