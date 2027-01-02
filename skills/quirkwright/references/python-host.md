# Python and Node as Windows host programs

What the Windows host does to Python run from an agent shell. Counts come from 33,544 Python tool calls in the owner's transcripts (mined 2026-12-03). The pythonwright plugin covers the same ground from the Python side (which interpreter has which module, house style); this page stands alone.

| Symptom | Host cause | Fix |
|---|---|---|
| `bash: -c: line N: unexpected EOF while looking for matching` (about 220) | Nested quotes in `python -c "..."` through Git Bash | One short expression per `-c`; anything longer goes in a `.py` file written with Write |
| Backslashes gone from a heredoc (about 780) | Claude Code before 2.1.340 halved `\\` ([escapes](escapes.md)); a hook written against that may still refuse the call | Update Claude Code and remove such a hook. On an older version write the `.py` file with Write |
| `UnicodeEncodeError: 'charmap'` (about 130) | Up to Python 3.14 the Git Bash console is cp1252; PowerShell 7 is utf-8; `PYTHONUTF8` unset | `PYTHONUTF8=1` or `-X utf8`; `sys.stdout.reconfigure(encoding="utf-8")` in scripts ([eol and encoding](eol-encoding.md)) |
| `python3` exits 49 with no output | `WindowsApps/python3.exe` is the Store alias stub | `python` or `py -3`; `QW doctor` reports the stub |
| `python` is not the version you expected | A venv's `Scripts` folder earlier on user PATH wins over the system install | `where python` (Git Bash: `which -a python`) and `py -0p`; call the wanted interpreter by path or `py -3.X` |
| `import torch` (or another package of thousands of files) sits for minutes, no output, almost no CPU | The drive with the environment is busy: each small read waits behind another program's work. Not a hang and not a broken install | See the drive's active time in Task Manager. Make the environment on another drive (the same import then took 11 s), or wait; stop nobody else's program |
| A numpy or torch CPU job takes far longer than its size explains while other programs use the CPU | The maths library starts one thread per core and they all wait for the slowest | Cap it before the import: `OMP_NUM_THREADS=4`, `OPENBLAS_NUM_THREADS=4`, or `torch.set_num_threads(4)`. Measured with the CPU at 97%: 24 threads over 5 min, 4 threads 35 s |
| File written to `/tmp/x` from Python is not where bash looks (about 85) | MSYS path translation applies to command arguments, not to strings inside Python code | Drive paths (`C:/...`) or `tempfile.gettempdir()` in code |
| A Playwright script stops with `browserType.launch: Executable doesn't exist at ...\ms-playwright\chromium_headless_shell-...` | The Playwright package is installed and its own browser download is not | Launch the browser Windows already has: `chromium.launch({channel: 'msedge'})`. It prints a page to PDF headless like the bundled one (seen with Node, 2027-01-01). Download Playwright's browser only when the page must match Chromium exactly |
| `node -e "require('playwright')"` says `Cannot find module` though the package is installed | It is in a global or tool folder; Node looks beside the script and in `NODE_PATH` only | `NODE_PATH=<the node_modules folder that holds it>` in the same call |
