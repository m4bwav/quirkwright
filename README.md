# quirkwright

![quirkwright banner](.github/images/banner.jpg)

Rules and checks for AI coding agents running on a Windows host. Agents are mostly trained on Linux transcripts, so they trip over what Git Bash, the PowerShell tool, the file tools and Windows processes actually do: an argument such as `/rerun` turned into a folder path, a file quietly saved with CRLF, `$!` that is not the Windows pid, a wait loop that never sees the job fail.

quirkwright is one skill plus a small standard-library script, `qw.py`. The first three rules failed for a bare model on a clean run before they went in; what the model already does right is folded into one line so it costs almost nothing. The rules on reloading plugins and on auto mode come from real sessions that went wrong.

## What you get

- **The skill** ([SKILL.md](skills/quirkwright/SKILL.md)): six short rules, with references loaded only when a rule applies (escapes, line endings and encoding, processes, waits, paths, plugins, auto mode, Python on Windows).
- **`qw.py`** ([Python 3.9+](https://github.com/m4bwav/quirkwright/wiki/Install-Python), no dependencies, one JSON object out):
  - `check <files> [--expect-eol lf]`: CR bytes, control bytes, BOM, half-decoded escapes in what was just written; in Python and JavaScript also a command handed to `bash -c` as an argument, where Git Bash halves the backslashes.
  - `pid "<command>"`: real Windows pids for a command line, with start times, wait loops set aside.
  - `wait <log> --done RE --fail RE --deadline S`: waits on a log and stops on failure or deadline, never forever.
  - `hidden-run -- <cmd>`: runs a command on a hidden desktop, so a test that opens windows never takes the focus.
  - `automode list|plan|apply|revert [presets|all] [--rule TEXT] [--apply]`: Claude Code auto mode allow rules for the owner to run (an agent in auto mode cannot): presets for the false blocks seen most, dry run unless `--apply`, backup first, tagged rules that `revert` removes.
  - `doctor [--plugin NAME] [--claude-code VERSION]`: the Claude Code version it runs in and which since-fixed quirks that version still has, live shells, the `python3` Store stub, path headroom, stdout encoding, a plugin's installed version.
- **Hooks** ([hooks/](hooks/README.md)): refuse a kill by image name and byte-check every Write and Edit (warns only).

## Install

New to this? Start with [Getting started](https://github.com/m4bwav/quirkwright/wiki/Getting-Started): it walks through installing Python and the plugin, step by step per OS.

Claude Code:

```
claude plugin marketplace add m4bwav/quirkwright
claude plugin install quirkwright@quirkwright
```

Google Antigravity: `agy plugin install https://github.com/m4bwav/quirkwright`. It converts the hooks too, but they are written for Claude Code and untested there.

Or copy `skills/quirkwright/` into your agent's skills folder. The skill text is plain markdown, so Copilot, Codex and Cursor can read it too.

## Private notes

Facts about your own machine (hosts, ports, drive layout) go in `notes.md` inside `QUIRKWRIGHT_HOME` (default `~/.quirkwright`). The skill reads it at Step 0. Put a `leak-terms.txt` there too, and `tests/test_leak.py` fails if any of those terms ends up in a tracked file.

## Tests

```
python -m unittest discover -s tests
```

The eval suite (cases with a no-skill baseline) is in [skills/quirkwright/evals/evals.json](skills/quirkwright/evals/evals.json); how it runs is in [TESTS.md](skills/quirkwright/TESTS.md).

## Keeping current

Quirks change with every harness release: Claude Code fixed six of them in December 2026. So the skill is an evergreen unit: its claims carry versions, check dates and repros, and it is re-researched every week or two. See [MAINTENANCE.md](skills/quirkwright/MAINTENANCE.md).

## License

MIT. See [LICENSE](LICENSE).
