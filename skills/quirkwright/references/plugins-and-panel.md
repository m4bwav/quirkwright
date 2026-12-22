# Plugin cache and the VS Code panel

Checked: Claude Code 2.1.354 (VS Code extension) and its docs, Windows 11, 2026-12-22.

## Plugin cache

| Quirk | Rule | Repro |
|---|---|---|
| The plugin cache keeps every old version; a glob plus `head -1` reads the oldest. | Read `installPath` from `~/.claude/plugins/installed_plugins.json` (`qw.py doctor --plugin <name>`). A plugin from a local folder is read in place: `claude plugin list` prints `Read from: <folder>`. | `ls ~/.claude/plugins/cache/<marketplace>/<plugin>/` |
| Before 2.1.339, a skill whose plugin was installed mid-session was unknown to the Skill tool. Since then an open session loads a newly installed plugin on its own. | On an older version, or when it still says "Unknown skill": the user types `/reload-plugins` (agents cannot run slash commands); until then read the installed SKILL.md and run its scripts from `installPath`. | install, then call it in the same session |
| A plugin **update** still waits: `claude plugin update` changes the copy on disk, the open session keeps the old one. | The user types `/reload-plugins` at the desktop, or the next session has it. When it answers that the reload changes MCP tools, `--force` applies it at the cost of one uncached request. | update, then ask for the new behaviour |
| Advice to "restart Claude Code" or "start a new session" to load a change is outdated. | Skill edits load live (`/reload-skills` forces it). Over Remote Control `/reload-plugins` answers "isn't available over a remote connection in this session." and reloads nothing (documented), so start a fresh session from the phone; `/reload-skills` works remotely. A new session only for hooks, MCP, settings.json or CLAUDE.md the reload missed; never restart the desktop app. | none |
| claude.ai-synced skill copies under `~/.claude/skills/synced/` can be truncated. | Never edit or trust a synced copy; find the authoring source. | compare sizes with the source |

## VS Code chat panel

- A URL the user must paste elsewhere goes on the clipboard (`Set-Clipboard '<url>'`) and in the reply as a link. Code spans could not be copied there in November 2026; the chat has been rebuilt since (2.1.333 and later) and this was not checked again.
- Bare `file:///` URLs and backticked paths render as dead text: name files as markdown links with forward slashes and `%20` for spaces.
