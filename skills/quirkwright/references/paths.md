# Working directory, paths, network names, interpreters

Checked: Claude Code 2.1.354, Git Bash and PowerShell 7, Windows 11, 2026-12-22.

| Quirk | Rule | Repro |
|---|---|---|
| .NET file APIs (`[IO.File]::ReadAllText`, `::Exists`) ignore `Set-Location`; relative paths resolve against the process start folder. | Pass absolute paths to `[IO.File]`, or `(Resolve-Path x).Path`. | `Set-Location $env:TEMP; New-Item n.txt; [IO.File]::Exists("n.txt")` is False |
| Before 2.1.346, local-scope MCP servers were keyed by the exact path string in `~/.claude.json`; a session opened as `d:\x` missed servers added under `D:/x`. | On an older version start the session from the folder spelt as the key; `qw.py doctor` reports a case-only mismatch there. | `claude mcp list` from both spellings |
| Paths over about 260 characters fail (git "Filename too long" even with `core.longpaths`, .NET test hosts, Python opens). | Keep clone, build and test targets short (under ~150 chars); `qw.py doctor` shows headroom; `\\?\` prefix for long opens in code. | `git clone <repo> <200-char path>` |
| A Bash call that ends with its `cd` in a folder deeper than 260 characters: every later Bash, Grep, Glob and subagent call in the session fails, and only a restart helps (reported on 2.1.330, open: anthropics/claude-code#111681). | Never leave the shell in a deep folder: use `git -C`, a subshell `( cd x && ... )` or absolute paths. | none (ends the session) |
| `localhost` tries `::1` first: against an IPv4-only server every new connection from Python (`urllib`) or PowerShell costs 2 s (2,030 to 2,070 ms, against 1 to 37 ms for `127.0.0.1`). `curl` tries both and is not slowed, so it does not show the problem. | Write `127.0.0.1` for local services. | time `urllib.request.urlopen` on both names |
| Write to a temporary file, then rename it onto the real one: refused while any program has the real one open, even for reading (`os.replace`: PermissionError 5, Node: `EPERM`), or while the temporary one is still open (32). On Linux both work. Checked 2026-12-23. | Close your own handles first, then try again for a second or two before you give up. Do not delete the real file to make room. | `python -c "import os; open('a','w').close(); f=open('b','w'); os.replace('a','b')"` |
| `TEMP` can hold a short 8.3 name (`C:\Users\RUNNER~1\...`), and `tempfile.gettempdir()` and Node's `os.tmpdir()` pass it on. The same folder then does not equal its long name. `os.path.abspath` and `fs.realpathSync` leave it short. Checked 2026-12-23. | Compare with `os.path.samefile`, or after `os.path.realpath` on both sides; in Node `fs.realpathSync.native`. | `python -c "import os,tempfile; d=tempfile.gettempdir(); print(d, os.path.realpath(d))"` with a short name in `TEMP` |
| A `~/.ssh/config` copied from a Mac has `UseKeychain`: Windows OpenSSH and Git Bash ssh exit 255 with `Bad configuration option`. | Put `IgnoreUnknown UseKeychain` at the top (it covers only lines after it); `qw.py doctor` flags unguarded lines. | `ssh -G <host>` |
| `python3` in Git Bash may be the Windows Store stub. | Use `python` or `py -3` on Windows in every shell; `qw.py doctor` reports the stub. | `python3 --version` |
| A quoted interpreter path with spaces breaks hook commands run through PowerShell. | `py -3 "<script>"` or a space-free interpreter path. | none |
| `cmd //c mklink /J` from Git Bash fails ("syntax incorrect"). | Make junctions from PowerShell: `New-Item -ItemType Junction -Path a -Target b`. | `cmd //c mklink /J a b` |

Parallel Bash calls were reported to share one cwd (a `cd` in one breaking a sibling); not reproduced 2026-11-15. Absolute paths in every call cost nothing either way.
