# Escapes and backslashes

Checked: Claude Code 2.1.354, Bash tool = Git Bash, Write and Edit tools, Windows 11, 2026-12-22. Claude Code fixed three of these in December 2026, so the version decides: `qw.py doctor` names the running one (the VS Code extension carries its own, so `claude --version` in a shell can name another).

| Quirk | Versions | Rule | Repro |
|---|---|---|---|
| A doubled backslash in a Bash command arrives single, even in a quoted heredoc (`<<'EOF'`). Generated code gets a real line break where it wanted an escaped one. | before 2.1.340 (2026-12-08) | On an older version write the file with the Write tool, or build the character in code: `chr(92)` (Python), `String.fromCharCode(92)` (node). | `cat <<'EOF' \| od -c` with two backslashes in the body: prints two since 2.1.340 |
| A hook that doubles backslashes in Bash commands, or refuses them, to make up for that. | from 2.1.340 | Remove it. Bash refuses most commands whose backslashes a hook doubled (2.1.341): `rm` could hit the wrong files. | none |
| Write, Edit and Bash turn a written escape such as backslash-u003c into the character; Edit then refuses as a no-op. | before 2.1.349 (2026-12-16) | On an older version build the escape in code (`chr(92) + "u003c"`); `qw.py check` flags half-decoded `u00XX`. | Write a file holding the escape, `grep -c u003c` gives 0 |
| A long Bash command is cut short, often seen as `unexpected EOF` on a quote that was closed. | before 2.1.337; over about 30,000 characters before 2.1.354 | Write long text with the Write tool, pass its path. | none |
| Windows paths in a plain Python string turn `\v \f \a \b` and octal runs into control bytes, silently. | all (Python) | Forward slashes in paths (Windows accepts them), or raw strings. Regex always raw. Then `qw.py check`. | `python -c "print(repr('D:\video'))"` shows `\x0b` |
| Git Bash (MSYS) rewrites an argument starting with `/` into a Windows path (`/rerun` became `C:/Program Files/Git/rerun`; `tasklist /FI` too). | all | Prefix `MSYS_NO_PATHCONV=1`, double the slash (`//FI`), or run it from the PowerShell tool. | `python -c "import sys;print(sys.argv)" /foo` |

The Write and Edit tools keep trailing spaces (2.1.354); an earlier note here said they strip them.

Unverified (no repro): the PowerShell tool's safety check can read a regex as a path being deleted; put deletes in their own call.
