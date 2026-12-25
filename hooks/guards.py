#!/usr/bin/env python3
"""quirkwright hooks (see hooks/README.md).

  guards.py kill      PreToolUse Bash|PowerShell: refuse kills by image name of python/node
  guards.py check     PostToolUse Write|Edit: run qw.py check on the written file, report damage

Reads the hook JSON on stdin. Exit 2 with a message on stderr blocks (kill only);
the check never blocks and prints JSON with additionalContext.
"""
import json
import os
import re
import subprocess
import sys

KILL_PATTERNS = [
    r"taskkill\b[^|;&]*(/|//|-)im\s+\"?(python|pythonw|py|node)(\.exe)?",
    r"Stop-Process\b[^|;&]*-Name\s+\"?(python|pythonw|py|node)",
    r"\b(pkill|killall)\b[^|;&]*\b(python3?|node)\b",
]


def kill_verdict(cmd):
    for p in KILL_PATTERNS:
        if re.search(p, cmd, re.IGNORECASE):
            return ("quirkwright: refused a kill by image name; it ends other sessions' jobs and servers. "
                    "Find the pid with qw.py pid \"<full command>\" and kill that pid.")
    return None


def emit(event, text):
    sys.stdout.write(json.dumps({"hookSpecificOutput": {"hookEventName": event, "additionalContext": text}}))


def main(argv):
    mode = argv[1] if len(argv) > 1 else ""
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return 0
    ti = data.get("tool_input") or {}
    if mode == "kill":
        msg = kill_verdict(ti.get("command") or "")
        if msg:
            sys.stderr.write(msg + "\n")
            return 2
    elif mode == "check":
        path = ti.get("file_path")
        if path and os.path.isfile(path):
            hw = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "quirkwright", "scripts", "qw.py")
            r = subprocess.run([sys.executable, hw, "check", path], capture_output=True, text=True, encoding="utf-8")
            if r.returncode == 1:
                try:
                    row = json.loads(r.stdout)["files"][path]
                except (ValueError, KeyError):
                    row = {"issues": ["unreadable"]}
                fix = " Line %s: %s." % (", ".join(map(str, row["bash_c_lines"])), row["fix"]) if row.get("fix") else ""
                emit("PostToolUse", "quirkwright: %s has %s; fix before relying on it.%s" % (path, ", ".join(row.get("issues", [])), fix))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
