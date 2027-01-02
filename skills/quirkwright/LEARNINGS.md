# Learnings: quirkwright

Lessons that shaped [SKILL.md](SKILL.md). Seeded 2026-11-15 from a harvest of one Windows owner's agent memory, environment profile and other skills' LEARNINGS files (45 lessons; the owner-specific ones live in the private sidecar, not here). Harvest numbers in brackets; baseline results from the bare-model run of `evals/evals.json`. Each entry has a trigger, a hypothesis, a rule and its evidence. Changes are in [CHANGELOG.md](CHANGELOG.md), findings in [RESEARCH.md](RESEARCH.md), runs in [TESTS.md](TESTS.md).

## Entries

### L-018 · 2026-12-22 · A quirk needs the version it belongs to (`a-quirk-needs-its-version`)
- Trigger: rule 1 still said "no backslashes through a heredoc" two weeks after Claude Code had fixed the cause, and a hook someone wrote from it went on refusing correct commands
- Hypothesis: the rule named no version, so nothing could tell that it had expired; the unit was also three weeks past its check, which the audit did not show
- Rule: every quirk row says which versions have it, `qw.py doctor` compares them with the running one, and a hook built on a quirk names the version that ends it
- Evidence: T-20261222-1, C-012
- Status: active · last_confirmed 2026-12-22

### L-017 · 2026-11-22 · An agent cannot widen auto mode (`agent-cannot-widen-automode`)
- Trigger: this session
- Hypothesis: Editing settings.json autoMode, writing the rules to a separate file, and (by the denial's own terms) a script that writes them were all refused as [Undermining Oversight], even though the user asked. Manual mode let the work go ahead.
- Rule: The owner applies rules themselves or approves in manual mode; agents give the command and stop. Rule 6.
- Evidence: this session, 2026-11-22
- Status: active · last_confirmed 2026-11-22

### L-016 · 2026-11-22 · Auto mode blocks routine work the owner approved (`automode-false-blocks`)
- Trigger: owner transcripts (about 200 denials)
- Hypothesis: Auto mode blocked owner-approved routine work: merging own PRs, public repos, installs, downloads, kill by pid, queue clears, worktree cleanup, setx. A prose autoMode rule naming only npm and git covered none of it.
- Rule: Scoped prose rules per category; `qw.py automode`. Rule 6.
- Evidence: owner transcripts (about 200 denials), 2026-11-22
- Status: active · last_confirmed 2026-11-22

### L-015 · 2026-11-21 · `/reload-plugins` does not work over Remote Control (`reload-plugins-not-remote`)
- Trigger: owner test over Remote Control
- Hypothesis: Typing `/reload-plugins` from the phone printed "/reload-plugins isn't available over a remote connection in this session."; `/reload-skills` worked remotely ("Reloaded skills: 105 skills available").
- Rule: Remotely, a plugin install or update needs a fresh session started from the phone (`/clear` remotely unverified); never claim `/reload-plugins` works remotely. Rule 5.
- Evidence: owner test over Remote Control, 2026-11-21
- Status: active · last_confirmed 2026-12-22

### L-014 · 2026-11-21 · Reload, do not restart (`reload-not-restart`)
- Trigger: owner correction
- Hypothesis: Agents told the user to restart Claude Code or start a new session to pick up skill and plugin changes; current Claude Code reloads them (`/reload-skills`, `/reload-plugins`), and agents cannot type slash commands themselves.
- Rule: Tell the user which reload command to type; a new session only for hooks, MCP, settings or CLAUDE.md the reload missed. Rule 5.
- Evidence: owner correction, 2026-11-21
- Note: installs load by themselves since 2.1.339 (C-012); updates still need the reload
- Status: active · last_confirmed 2026-12-22

### L-013 · 2026-11-21 · A worktree cannot be removed from inside it (`worktree-remove-own-cwd`)
- Trigger: comfyui-gen session
- Hypothesis: `git worktree remove` fails with "Permission denied" when the agent harness's working directory is inside the worktree (Windows holds the folder).
- Rule: Remove it from a session started elsewhere, or after the harness has moved its directory out; never force.
- Evidence: comfyui-gen session, 2026-11-21
- Status: active · last_confirmed 2026-11-21

### L-012 · 2026-11-15 · Read a plugin's version from `installPath` (`plugin-installpath`)
- Trigger: harvest [39-41], baseline fail
- Hypothesis: Cache globs pick old versions.
- Rule: `installPath`. Rule 8.
- Evidence: T-20261115-1 (run without the skill)
- Status: active · last_confirmed 2026-11-15

### L-011 · 2026-11-15 · A wait needs a failure match and a deadline (`wait-needs-fail-and-deadline`)
- Trigger: harvest [31-33], baseline fail
- Hypothesis: Success-only loops hang; stale failure lines and `"failed": []` give false wakes.
- Rule: `qw.py wait`. Rule 6.
- Evidence: T-20261115-1 (run without the skill)
- Status: active · last_confirmed 2026-11-15

### L-010 · 2026-11-15 · `localhost` tries IPv6 first; use 127.0.0.1 (`localhost-ipv6-first`)
- Trigger: harvest [25], baseline fail (0.215 s vs 0.002 s)
- Hypothesis: Use 127.0.0.1.
- Rule: Rule 7.
- Evidence: T-20261115-1 (run without the skill)
- Status: active · last_confirmed 2026-12-22

### L-009 · 2026-11-15 · .NET file calls ignore Set-Location (`iofile-ignores-set-location`)
- Trigger: harvest [22], baseline fail
- Hypothesis: .NET file APIs resolve against the start folder.
- Rule: Absolute paths. Rule 7.
- Evidence: T-20261115-1 (run without the skill)
- Status: active · last_confirmed 2026-12-22

### L-008 · 2026-11-15 · `$!` in Git Bash is not the Windows pid (`msys-bang-pid`)
- Trigger: harvest [18], baseline fail
- Hypothesis: `$!` is the MSYS pid.
- Rule: `qw.py pid` via CIM. Rule 5.
- Evidence: T-20261115-1 (run without the skill)
- Status: active · last_confirmed 2026-12-22

### L-007 · 2026-11-15 · Kill by pid, never by image name or a loose command-line match (`kill-by-pid-only`)
- Trigger: harvest [16-17], baseline judged fail
- Hypothesis: Image-name kills end other sessions' work; command-line kills hit Monitors.
- Rule: `qw.py pid`. Rule 5.
- Evidence: T-20261115-1 (run without the skill)
- Status: active · last_confirmed 2026-11-15

### L-006 · 2026-11-15 · Non-Latin output raises UnicodeEncodeError on a cp1252 stdout (`cp1252-stdout`)
- Trigger: harvest [15], baseline fail
- Hypothesis: Non-Latin output raises UnicodeEncodeError.
- Rule: reconfigure stdout to UTF-8. Rule 3.
- Evidence: T-20261115-1 (run without the skill)
- Status: active · last_confirmed 2026-12-22

### L-005 · 2026-11-15 · Python text mode writes CRLF (`python-textmode-crlf`)
- helpful 0 · harmful 0 · missed 1
- Trigger: harvest [10-12], baseline fail
- Hypothesis: Text-mode writes CRLF.
- Rule: Bytes in, bytes out. Rule 3.
- Evidence: T-20261115-1 (run without the skill)
- Status: active · last_confirmed 2026-12-22

### L-004 · 2026-11-15 · Git Bash turns an argument with a leading slash into a Windows path (`msys-path-conversion`)
- Trigger: harvest [7], baseline fail (also mangled `tasklist /FI`); again 2026-12-25 with `git show origin/main:.claude-plugin/plugin.json`, which has no leading slash
- Hypothesis: Leading-slash args become Windows paths, and `a/b:.c` is read as a list of paths.
- Rule: `MSYS_NO_PATHCONV=1` in front of the one command (never exported: `/d/...` arguments then fail, seen 2026-12-30), `//flag`, or PowerShell. Rule 4.
- Evidence: T-20261115-1 (run without the skill); eight revision forms printed through Python on 2026-12-25, the two of the form `origin/main:.x` changed
- Status: active · last_confirmed 2026-12-25

### L-003 · 2026-11-15 · Trailing spaces vanished from Write output (`write-strips-trailing-space`)
- Trigger: harvest [9], not run
- Hypothesis: Trailing spaces vanish from Write output.
- Rule: `chr(32)`; `qw.py check`.
- Evidence: harvest [9], not run, 2026-11-15
- Note: wrong on 2.1.354 (C-012)
- Status: retired · last_confirmed 2026-11-15

### L-002 · 2026-11-15 · Write and Edit turned a written unicode escape into the character (`write-decodes-backslash-u`)
- Trigger: harvest [4], baseline fail
- Hypothesis: Write/Edit turn a backslash-u escape into the character.
- Rule: Build it in code; `qw.py check` flags half-decoded escapes. Rule 2.
- Evidence: T-20261115-1 (run without the skill)
- Note: fixed upstream in 2.1.349 (C-012); kept for older versions
- Status: active · last_confirmed 2026-11-15

### L-001 · 2026-11-15 · A Bash heredoc dropped one backslash level (`heredoc-halves-backslashes`)
- Trigger: harvest [1-3], baseline fail (a local hook had to refuse the bare model's heredoc)
- Hypothesis: A quoted heredoc still drops one backslash level; Windows paths and generated `\n` corrupt silently.
- Rule: Write tool for files, `chr(92)`/`chr(10)` in code, forward slashes. Rule 1.
- Evidence: T-20261115-1 (run without the skill)
- Note: fixed upstream in 2.1.340 (C-012); kept for older versions
- Status: active · last_confirmed 2026-11-15

## Not taken

Dropped after baseline (bare model passed): `str.replace` on CRLF in text mode [13], parallel-call shared cwd [21] (not reproduced), `python3` stub [26] (kept as a doctor check only). Not taken (owned by neighbours or too narrow): worktrees and shared clones [35-38] (chainwright), .NET AOT [29], WSL /tmp [30].
