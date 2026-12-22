# Python as a Windows host program

What the Windows host does to Python run from an agent shell. Counts come from 33,544 Python tool calls in the owner's transcripts (mined 2026-12-03). The pythonwright plugin covers the same ground from the Python side (which interpreter has which module, house style); this page stands alone.

| Symptom | Host cause | Fix |
|---|---|---|
| `bash: -c: line N: unexpected EOF while looking for matching` (about 220) | Nested quotes in `python -c "..."` through Git Bash | One short expression per `-c`; anything longer goes in a `.py` file written with Write |
| Backslashes gone from a heredoc (about 780) | Claude Code before 2.1.340 halved `\\` ([escapes](escapes.md)); a hook written against that may still refuse the call | Update Claude Code and remove such a hook. On an older version write the `.py` file with Write |
| `UnicodeEncodeError: 'charmap'` (about 130) | Up to Python 3.14 the Git Bash console is cp1252; PowerShell 7 is utf-8; `PYTHONUTF8` unset | `PYTHONUTF8=1` or `-X utf8`; `sys.stdout.reconfigure(encoding="utf-8")` in scripts ([eol and encoding](eol-encoding.md)) |
| `python3` exits 49 with no output | `WindowsApps/python3.exe` is the Store alias stub | `python` or `py -3`; `QW doctor` reports the stub |
| `python` is not the version you expected | A venv's `Scripts` folder earlier on user PATH wins over the system install | `where python` (Git Bash: `which -a python`) and `py -0p`; call the wanted interpreter by path or `py -3.X` |
| File written to `/tmp/x` from Python is not where bash looks (about 85) | MSYS path translation applies to command arguments, not to strings inside Python code | Drive paths (`C:/...`) or `tempfile.gettempdir()` in code |
