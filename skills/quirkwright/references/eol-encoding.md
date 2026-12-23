# Line endings and encoding

Checked: Claude Code 2.1.354, Git Bash and PowerShell 7, Python 3.14, Windows 11, 2026-12-22 (rows with a date: on that date).

| Quirk | Rule | Repro |
|---|---|---|
| Python text mode writes CRLF on Windows: an LF file rewritten with `open(p, 'w')` becomes a whole-file diff. | Read and write bytes (`rb`/`wb`), detect the file's newline, keep it. Or pass `newline=''` and write what you read. | `open('t','w').write('a' + chr(10))`, count byte 13: 1 |
| The Write tool has produced CRLF on one host and LF on another. | After a batch of writes run `qw.py check --expect-eol lf <files>` where the repo is LF. | `qw.py check <file>` shows `eol` |
| The Edit tool rewrites every line ending of a file that mixes CRLF and LF before Claude Code 2.1.339. | On an older version check `git diff --stat` after an edit; make such files one kind first. | none |
| Git Bash's `sed`, `awk` and `grep` drop the CR of every line, in place (`sed -i`) and into a new file. One word changed in a CRLF file becomes a whole-file diff. Checked 2026-12-23 (sed 4.9, awk 5.4, grep 3.0). | `sed -b -i`, `awk -v BINMODE=3`, `grep -U` or `perl -pi`; `cat`, `head`, `sort`, `tr`, `cut` and `uniq` keep it. In git, `git diff --stat` far above `git diff --ignore-cr-at-eol --stat` shows it, and `unix2dos <file>` puts a file back that was CRLF throughout. | `printf 'a\r\nb\r\n' > t; sed -i s/a/c/ t; od -c t` shows no `\r` |
| The same tools say that a CRLF file has none: `grep -c $'\r' <file>` prints 0 and `sed -n l` shows `a$`. Checked 2026-12-23. | `qw.py check`, `file`, `git ls-files --eol` or `grep -U -c $'\r'`. | `printf 'a\r\nb\r\n' > t; grep -c $'\r' t` prints 0, with `-U` 2 |
| `npm install` rewrites lockfiles with CRLF. (unverified here) | Check `git diff --stat` for whole-file diffs; normalise byte-wise. | `npm install` in an LF repo |
| Up to Python 3.14, stdout to a console, pipe or redirect is cp1252: non-Latin text raises UnicodeEncodeError. Piped stdin decodes as cp1252 too. Python 3.15 (2026-10-09) uses UTF-8 by default (PEP 686); it still writes CRLF in text mode. | `sys.stdout.reconfigure(encoding="utf-8")` (stdin, stderr too) in every script; `PYTHONIOENCODING=utf-8` for one-off runs; name `encoding="utf-8"` on every `open`. | `python -c "print(chr(0x5eb7))" > x.txt` exits 1 |

A plain `str.replace` on text read in text mode works on CRLF files (newlines are translated); it misses only on text decoded from `rb` bytes. `assert old in s` before replacing either way. Git's "LF will be replaced by CRLF" warning under `text=auto` is harmless.

Text already mangled (UTF-8 read as cp1252, e.g. "Ã©" for "é"): try `s.encode("cp1252").decode("utf-8")` and keep the original on error; for layered mojibake use ftfy (Apache-2.0) with `fix_text(s, uncurl_quotes=False)`, since by default it straightens curly quotes. Bytes cp1252 leaves undefined are lost and neither can restore them. Source: https://github.com/rspeer/python-ftfy
