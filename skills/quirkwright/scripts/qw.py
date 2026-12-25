#!/usr/bin/env python3
"""qw.py - Windows host checks for coding agents (stdlib, Python 3.9+).

Commands (each prints one JSON object):
  check <files...>                 byte damage: CR, control bytes, BOM, lost backslash-u, trailing spaces
  pid <pattern> [--all]            real Windows pid(s) of processes whose command line matches
  wait --done RE --fail RE --deadline S <log>   wait for success or NEW failure lines, with a deadline
  hidden-run [--timeout S] [--log F] -- <cmd...>   run on a hidden desktop: its windows never take focus
  doctor [--plugin NAME] [--claude-code V]   Claude Code version and the fixed quirks it still has, shell tools,
                                   python3 stub, path headroom, installPath, ssh config macOS-only options

harvestwright: d12-cwtfigo https://github.com/DozenTwelve/CWTFIGO tier - 2026-12-01 (doctor ssh_config)

Exit codes: 0 ok, 1 findings / failure / timeout, 2 usage error.
"""
import argparse
import ast
import contextlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import warnings

BS = chr(92)
CONTROL_OK = {9, 10, 13}
STDOUT_ENCODING = getattr(sys.stdout, "encoding", None)  # as Python opened it; main() then switches stdout to UTF-8


def out(obj, code=0):
    sys.stdout.write(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")
    return code


# ---------- check ----------

def check_bytes(data):
    cr = data.count(13)
    lf = data.count(10)
    crlf = data.count(b"\r\n")
    controls = []
    for i, b in enumerate(data):
        if b < 32 and b not in CONTROL_OK:
            line = data.count(10, 0, i) + 1
            controls.append({"line": line, "byte": b})
    bom = data.startswith(b"\xef\xbb\xbf")
    text = data.decode("utf-8", errors="replace")
    lines = text.splitlines()
    trailing = [n + 1 for n, ln in enumerate(lines) if ln != ln.rstrip(" \t")]
    # A decoded escape cannot be told apart from intent, so report escapes that look
    # half-decoded: 'u00' plus two hex digits with no backslash in front.
    lost_u = [n + 1 for n, ln in enumerate(lines) if re.search(r"(?<![\\\w])u00[0-9a-fA-F]{2}\b", ln)]
    mixed = cr > 0 and crlf not in (0, lf)
    issues = []
    if controls:
        issues.append("control-bytes")
    if mixed:
        issues.append("mixed-eol")
    if bom:
        issues.append("bom")
    if lost_u:
        issues.append("lost-backslash-u")
    return {
        "cr": cr,
        "lf": lf,
        "eol": "none" if lf == 0 else ("crlf" if crlf == lf else ("lf" if cr == 0 else "mixed")),
        "controls": controls[:20],
        "bom": bom,
        "trailing_space_lines": trailing[:20],
        "lost_backslash_u_lines": lost_u[:20],
        "issues": issues,
    }


# harvestwright: freehand-windows-shell https://github.com/microsoft/FreeHand/blob/main/src/freehand/runtime/osutil.py tier - 2026-12-25
# bash -c with the command in a list of arguments: Git Bash takes its command line apart by rules of its own and makes one
# backslash of two. A literal without a backslash is safe; a variable can hold anything.
# Python puts the program into the list, Node's spawn before it: spawn("bash", ["-c", command]).
SHELL_ARG = re.compile(r"""(?ix)(?:["'](?!-)[^"'\n]*\b(?:ba)?sh(?:\.exe)?["'] (?:\s*\))? | \b(?!\w*(?:powershell|pwsh))\w*(?:bash|shell)\w* (?:["']\s*\])? \)* | \bsh)
                           \s* (?: , (?:\s*(?:\#|//)[^\n]*\n)? \s* (?:\[\s*)? | \]\s*\+\s*\[\s* )
                           (?:["'](?:--?[\w-]+|pipefail)["'] \s*,\s*)*? ["']-[a-z]*c["'] \s*,\s*
                           (?P<cmd>[rbuf]{0,2}(?P<q>\"\"\"|\'\'\'|["'`])(?:\\.|(?!(?P=q))[\s\S])*(?P=q) \s*[,\])] | )""")
# The same in one string for a shell: os.system("bash -c ..."), execSync(`bash -c "${cmd}"`)
SHELL_LINE = re.compile(r"""(?ix)\b(?:system|popen|exec(?:Sync)?|run|call|check_call|check_output|getoutput) \(\s*
                            (?P<cmd>[rbuf]{0,2}["'`][^\n]*?\b(?:ba)?sh(?:\.exe)?["']?\s+(?:-[\w-]+\s+)*?-[a-z]*c\s[^\n]*)""")
ELSEWHERE = re.compile(r"""["'][\w-]*(?:docker|podman|wsl|ssh|kubectl)[\w-]*(?:\.exe)?["']""", re.I)  # a bash that no Git Bash starts
SHELL_ARG_FIX = ("Git Bash halves doubled backslashes in a command given as an argument: pass it on stdin "
                 "(bash -s) or in an environment variable (bash -c 'eval \"$CMD\"')")


def may_lose(cmd):
    """Can the command hold a doubled backslash, or is it not known here?"""
    prefix = re.match(r"[rbuf]*", cmd, re.I)[0].lower()
    if not cmd or "f" in prefix and re.search(r"(?<!\{)\{(?!\{)", cmd) or "${" in cmd and "`" in cmd:
        return True
    return "\\" * (2 if "r" in prefix else 4) in cmd


def not_code(text):
    """Line numbers of the block comments of a JavaScript source and of the docstrings of a Python one."""
    lines = set()
    for m in re.finditer(r"(?ms)^[ \t]*/\*.*?\*/", text):
        first = text.count("\n", 0, m.start()) + 1
        lines.update(range(first, first + m[0].count("\n") + 1))
    with contextlib.suppress(SyntaxError, ValueError, RecursionError), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                lines.update(range(node.lineno, node.end_lineno + 1))
    return lines


def in_words(before):
    """Is the end of this piece of a line inside a comment or a string that was opened on it?"""
    quote = ""
    for m in re.finditer(r"""\\.|["'`]|(?:^|(?<=\s))(?:\#|//)""", before):
        if m[0] in ("#", "//"):
            if not quote:
                return True
        elif m[0][0] != "\\":
            quote = "" if quote == m[0] else quote or m[0]
    return bool(quote)


def shell_arg_lines(text):
    """Lines of a Python or JavaScript source that hand a command with a doubled backslash, or an unknown one, to bash -c."""
    found, skip = set(), not_code(text)
    for rx in (SHELL_ARG, SHELL_LINE):
        for m in rx.finditer(text):
            line = text.count("\n", 0, m.start()) + 1
            if line in skip:
                continue
            before = text[text.rfind("\n", 0, m.start()) + 1:m.start()]
            if re.match(r"""\w+["']""", m[0]):  # os.environ["GIT_BASH"]: the match begins inside the quotes
                before = before[:-1]
            call = text[max(text.rfind("(", 0, m.start()), m.start() - 300, 0):m.start()]
            joined = rx is SHELL_LINE and re.search(r"""["'`]\s*\+""", m["cmd"])
            if (joined or may_lose(m["cmd"])) and not in_words(before) and not ELSEWHERE.search(call):
                found.add(line)
    return sorted(found)


def cmd_check(args):
    results = {}
    bad = False
    for p in args.files:
        try:
            with open(p, "rb") as f:
                data = f.read()
        except OSError as e:
            results[p] = {"error": str(e)}
            bad = True
            continue
        r = check_bytes(data)
        if args.expect_eol and r["eol"] not in ("none", args.expect_eol):
            r["issues"].append("eol-not-" + args.expect_eol)
        if p.lower().endswith((".py", ".js", ".mjs", ".cjs", ".ts", ".jsx", ".tsx")):
            at = shell_arg_lines(data.decode("utf-8", errors="replace"))
            if at:
                r["issues"].append("bash-c-argument")
                r.update(bash_c_lines=at[:20], fix=SHELL_ARG_FIX)
        results[p] = r
        bad = bad or bool(r["issues"])
    return out({"ok": not bad, "files": results}, 1 if bad else 0)


# ---------- pid ----------

def list_processes():
    """Return [{pid, name, start, cmd}] using CIM on Windows, ps elsewhere."""
    if os.name == "nt":
        ps = shutil.which("pwsh") or shutil.which("powershell")
        if not ps:
            return None
        script = ("Get-CimInstance Win32_Process | Select-Object ProcessId,Name,"
                  "@{n='Start';e={$_.CreationDate.ToString('s')}},CommandLine | ConvertTo-Json -Compress")
        r = subprocess.run([ps, "-NoProfile", "-Command", script], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=60)
        rows = json.loads(r.stdout or "[]")
        if isinstance(rows, dict):
            rows = [rows]
        return [{"pid": x.get("ProcessId"), "name": x.get("Name"), "start": x.get("Start"),
                 "cmd": x.get("CommandLine") or ""} for x in rows]
    r = subprocess.run(["ps", "-eo", "pid=,lstart=,args="], capture_output=True, text=True)
    rows = []
    for ln in r.stdout.splitlines():
        parts = ln.split(None, 6)
        if len(parts) < 7:
            continue
        rows.append({"pid": int(parts[0]), "name": os.path.basename(parts[6].split()[0]),
                     "start": " ".join(parts[1:6]), "cmd": parts[6]})
    return rows


MONITOR_HINTS = ("until ", "while ", "Monitor", "tail -f", "Get-Content -Wait")


def normalize_cmd(cmd):
    """'"C:\\...\\sleep.exe" 60' -> 'sleep 60', so a pattern matches how the command was typed."""
    m = re.match(r'\s*"([^"]+)"(.*)$', cmd) or re.match(r'\s*(\S+)(.*)$', cmd)
    if not m:
        return cmd
    exe = re.split(r"[\\/]", m.group(1))[-1]
    if exe.lower().endswith(".exe"):
        exe = exe[:-4]
    return exe + m.group(2)


def filter_procs(rows, pattern, include_all=False, self_pid=None):
    rx = re.compile(pattern)
    hits = []
    for p in rows:
        if p["pid"] == self_pid:
            continue
        cmd = p.get("cmd") or ""
        if not (rx.search(cmd) or rx.search(normalize_cmd(cmd))):
            continue
        if "qw.py" in cmd and " pid " in cmd:
            continue
        looks_monitor = any(h in cmd for h in MONITOR_HINTS)
        if looks_monitor and not include_all:
            p = dict(p, skipped="looks like a wait loop or Monitor")
        hits.append(p)
    return hits


def cmd_pid(args):
    rows = list_processes()
    if rows is None:
        return out({"ok": False, "error": "no PowerShell found to query CIM"}, 1)
    hits = filter_procs(rows, args.pattern, args.all, os.getpid())
    real = [h for h in hits if "skipped" not in h]
    return out({"ok": bool(real), "pattern": args.pattern, "matches": real,
                "skipped": [h for h in hits if "skipped" in h],
                "note": "kill only these pids, after checking start time; never by image name"},
               0 if real else 1)


# ---------- wait ----------

def count_matches(path, rx):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return sum(1 for ln in f if rx.search(ln))
    except FileNotFoundError:
        return 0


def cmd_wait(args):
    done = re.compile(args.done)
    fail = re.compile(args.fail)
    base_done = count_matches(args.log, done) if args.new_only else 0
    base_fail = count_matches(args.log, fail)
    start = time.time()
    while True:
        d = count_matches(args.log, done)
        f = count_matches(args.log, fail)
        waited = round(time.time() - start, 1)
        if f > base_fail:
            return out({"ok": False, "result": "failed", "new_fail_lines": f - base_fail, "waited_s": waited}, 1)
        if d > base_done:
            return out({"ok": True, "result": "done", "waited_s": waited}, 0)
        if time.time() - start >= args.deadline:
            return out({"ok": False, "result": "deadline", "waited_s": waited,
                        "hint": "check the job is alive (qw.py pid) before waiting again"}, 1)
        time.sleep(args.interval)


# ---------- hidden-run ----------
# Runs a command on a fresh Win32 desktop (CreateDesktopW + STARTUPINFO.lpDesktop) so its windows
# never take the mouse, keyboard or foreground from the user. Children inherit the desktop. A job
# object holds the process tree: on timeout only what this call started is killed.

def _hidden_run_win(cmdline, timeout, log_path):
    import ctypes
    import ctypes.wintypes as W
    import msvcrt

    u32 = ctypes.WinDLL("user32", use_last_error=True)
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)

    class STARTUPINFO(ctypes.Structure):
        _fields_ = [("cb", W.DWORD), ("lpReserved", W.LPWSTR), ("lpDesktop", W.LPWSTR),
                    ("lpTitle", W.LPWSTR), ("dwX", W.DWORD), ("dwY", W.DWORD), ("dwXSize", W.DWORD),
                    ("dwYSize", W.DWORD), ("dwXCountChars", W.DWORD), ("dwYCountChars", W.DWORD),
                    ("dwFillAttribute", W.DWORD), ("dwFlags", W.DWORD), ("wShowWindow", W.WORD),
                    ("cbReserved2", W.WORD), ("lpReserved2", ctypes.c_void_p), ("hStdInput", W.HANDLE),
                    ("hStdOutput", W.HANDLE), ("hStdError", W.HANDLE)]

    class PROCINFO(ctypes.Structure):
        _fields_ = [("hProcess", W.HANDLE), ("hThread", W.HANDLE), ("dwProcessId", W.DWORD),
                    ("dwThreadId", W.DWORD)]

    class BASIC_LIMIT(ctypes.Structure):
        _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                    ("LimitFlags", W.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                    ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", W.DWORD),
                    ("Affinity", ctypes.c_size_t), ("PriorityClass", W.DWORD), ("SchedulingClass", W.DWORD)]

    class EXT_LIMIT(ctypes.Structure):
        _fields_ = [("BasicLimitInformation", BASIC_LIMIT), ("IoInfo", ctypes.c_uint64 * 6),
                    ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                    ("PeakProcessMemoryUsed", ctypes.c_size_t), ("PeakJobMemoryUsed", ctypes.c_size_t)]

    u32.CreateDesktopW.restype = W.HANDLE
    u32.GetForegroundWindow.restype = W.HWND
    k32.CreateJobObjectW.restype = W.HANDLE
    enum_proc = ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)

    name = "qw-hidden-%d-%d" % (os.getpid(), int(time.time() * 1000) % 100000)
    hdesk = u32.CreateDesktopW(name, None, None, 0, 0x10000000, None)  # GENERIC_ALL
    if not hdesk:
        return {"ok": False, "error": "CreateDesktopW failed", "winerror": ctypes.get_last_error()}, 1
    job = k32.CreateJobObjectW(None, None)
    info = EXT_LIMIT()
    info.BasicLimitInformation.LimitFlags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    k32.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info))

    log_f = open(log_path, "ab") if log_path else None
    out_fd = log_f.fileno() if log_f else sys.stderr.fileno()
    h_out = msvcrt.get_osfhandle(out_fd)
    os.set_handle_inheritable(h_out, True)
    si = STARTUPINFO()
    si.cb = ctypes.sizeof(si)
    si.lpDesktop = name
    si.dwFlags = 0x100  # STARTF_USESTDHANDLES
    si.hStdInput = None
    si.hStdOutput = h_out
    si.hStdError = h_out
    pi = PROCINFO()
    fg_before = u32.GetForegroundWindow()
    start = time.time()
    created = k32.CreateProcessW(None, ctypes.create_unicode_buffer(cmdline), None, None, True,
                                 0x4, None, None, ctypes.byref(si), ctypes.byref(pi))  # CREATE_SUSPENDED
    if not created:
        err = ctypes.get_last_error()
        u32.CloseDesktop(hdesk)
        k32.CloseHandle(job)
        if log_f:
            log_f.close()
        return {"ok": False, "error": "CreateProcessW failed", "winerror": err, "cmd": cmdline}, 1
    k32.AssignProcessToJobObject(job, pi.hProcess)
    k32.ResumeThread(pi.hThread)

    seen = set()
    took_fg = False

    def cb(hwnd, _):
        if u32.IsWindowVisible(hwnd):
            seen.add(hwnd)
        return True

    cb_ref = enum_proc(cb)
    result = "exited"
    while True:
        if k32.WaitForSingleObject(pi.hProcess, 200) == 0:
            break
        u32.EnumDesktopWindows(hdesk, cb_ref, 0)
        fg = u32.GetForegroundWindow()
        if fg and fg != fg_before:
            pid = W.DWORD()
            u32.GetWindowThreadProcessId(fg, ctypes.byref(pid))
            if pid.value == pi.dwProcessId:
                took_fg = True
        if timeout and time.time() - start >= timeout:
            result = "timeout"
            k32.TerminateJobObject(job, 1)  # only the tree this call started
            k32.WaitForSingleObject(pi.hProcess, 5000)
            break
    code = W.DWORD()
    k32.GetExitCodeProcess(pi.hProcess, ctypes.byref(code))
    k32.CloseHandle(pi.hThread)
    k32.CloseHandle(pi.hProcess)
    k32.CloseHandle(job)  # kill-on-close ends any children the command left behind
    u32.CloseDesktop(hdesk)
    if log_f:
        log_f.close()
    rep = {"ok": result == "exited" and code.value == 0, "result": result, "exit_code": code.value,
           "pid": pi.dwProcessId, "desktop": name, "elapsed_s": round(time.time() - start, 2),
           "windows_seen": len(seen), "took_foreground": took_fg, "cmd": cmdline}
    if result == "exited" and not seen and time.time() - start < 1:
        rep["hint"] = ("exited fast with no window: Store/packaged apps (new Notepad, Calculator) hand off "
                       "to the default desktop or fail here; use a classic Win32 exe")
    return rep, 0 if rep["ok"] else 1


def cmd_hidden_run(args):
    cmd = list(args.command)
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    if not cmd:
        return out({"ok": False, "error": "give a command after --"}, 2)
    if sys.platform != "win32":
        return out({"ok": False, "error": "hidden-run needs Windows (CreateDesktopW)"}, 2)
    rep, code = _hidden_run_win(subprocess.list2cmdline(cmd), args.timeout, args.log)
    return out(rep, code)


# ---------- doctor ----------

# Quirks Claude Code has since fixed, each with the first version that has the fix (from its public changelog; the ones
# marked in references/ were also run here). Older versions still have them.
FIXED_IN = (
    ("plugin-install-needs-reload", (2, 1, 339)),
    ("edit-rewrites-mixed-line-ends", (2, 1, 339)),
    ("bash-halves-backslashes", (2, 1, 340)),
    ("mcp-servers-differ-by-path-spelling", (2, 1, 346)),
    ("file-tools-decode-unicode-escapes", (2, 1, 349)),
    ("long-sleep-refused", (2, 1, 349)),
)


def parse_version(text):
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", text or "")
    return tuple(int(x) for x in m.groups()) if m else None


def claude_code(env, run=subprocess.run):
    """The version of the Claude Code this call runs in: the VS Code extension carries its own, so `claude --version` in a
    shell can name another one. Empty when the caller is no Claude Code session."""
    exe = env.get("CLAUDE_CODE_EXECPATH") or ""
    m = re.search(r"claude-code-(\d+\.\d+\.\d+)", exe)
    if m:
        return {"version": m.group(1), "from": "the path in CLAUDE_CODE_EXECPATH"}
    if not exe:
        return {}
    try:
        r = run([exe, "--version"], capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.SubprocessError):
        return {}
    v = parse_version(r.stdout)
    return {"version": ".".join(map(str, v)), "from": "CLAUDE_CODE_EXECPATH --version"} if v else {}


def quirks_for(version):
    """(still there, fixed) for a version string; an unknown version counts as an old one."""
    v = parse_version(version)
    row = lambda name, fixed: "%s (fixed in %s)" % (name, ".".join(map(str, fixed)))
    old = [row(n, f) for n, f in FIXED_IN if v is None or v < f]
    return old, [row(n, f) for n, f in FIXED_IN if v is not None and v >= f]


def python3_stub():
    p = shutil.which("python3")
    if not p:
        return {"present": False}
    stub = "WindowsApps" in p
    return {"present": True, "path": p, "store_stub": stub}


def mcp_case(cwd, claude_json):
    try:
        with open(claude_json, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {"checked": False}
    keys = list((data.get("projects") or {}).keys())
    norm = lambda s: s.replace(BS, "/").rstrip("/")
    c = norm(cwd)
    exact = [k for k in keys if norm(k) == c]
    folded = [k for k in keys if norm(k).lower() == c.lower() and norm(k) != c]
    return {"checked": True, "exact_key": bool(exact), "case_mismatch_keys": folded}


MAC_ONLY_SSH = ("usekeychain",)


def ssh_config_mac_only(path):
    """Options only Apple's ssh knows; Windows and Git Bash ssh exit 255 on them unless an
    earlier IgnoreUnknown line names them. Include files are not followed."""
    import fnmatch
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
    except OSError:
        return {"checked": False}
    ignored, bad = [], []
    for n, raw in enumerate(lines, 1):
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        m = re.match(r"(\S+?)\s*(?:=|\s)\s*(.*)$", s)
        if not m:
            continue
        key, val = m.group(1).lower(), m.group(2).strip().strip('"')
        if key == "ignoreunknown":
            ignored += [p.strip().lower() for p in val.split(",") if p.strip()]
        elif key in MAC_ONLY_SSH and not any(fnmatch.fnmatchcase(key, p) for p in ignored):
            bad.append({"line": n, "option": m.group(1)})
    return {"checked": True, "path": path, "unguarded": bad}


def installed_path(name, plugins_json):
    try:
        with open(plugins_json, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return None
    found = []
    for key, entries in (data.get("plugins") or {}).items():
        if key.split("@")[0] != name:
            continue
        for e in entries if isinstance(entries, list) else [entries]:
            found.append({"key": key, "version": e.get("version"), "installPath": e.get("installPath")})
    return found


def cmd_doctor(args):
    home = os.path.expanduser("~")
    cwd = os.getcwd()
    cc = {"version": args.claude_code, "from": "--claude-code"} if args.claude_code else claude_code(os.environ)
    there, fixed = quirks_for(cc.get("version"))
    rep = {
        "claude_code": cc or {"version": None, "from": "not run by Claude Code; quirks listed as for an old version"},
        "quirks_there": there,
        "quirks_fixed": fixed,
        "platform": sys.platform,
        "python": sys.version.split()[0],
        "stdout_encoding": STDOUT_ENCODING,
        "shells": {n: bool(shutil.which(n)) for n in ("bash", "pwsh", "powershell", "py")},
        "msys": bool(os.environ.get("MSYSTEM")),
        "python3": python3_stub(),
        "cwd": cwd,
        "cwd_len": len(cwd),
        "path_headroom": 259 - len(cwd),
        "mcp_case": mcp_case(cwd, os.path.join(home, ".claude.json")),
        "ssh_config": ssh_config_mac_only(args.ssh_config or os.path.join(home, ".ssh", "config")),
    }
    if args.plugin:
        rep["plugin"] = installed_path(args.plugin, os.path.join(home, ".claude", "plugins", "installed_plugins.json"))
    warn = []
    if rep["python3"].get("store_stub"):
        warn.append("python3 is the Store stub: use python or py -3")
    if rep["path_headroom"] < 110:
        warn.append("cwd is deep: clones and builds here may pass 260 chars")
    if rep["mcp_case"].get("case_mismatch_keys") and any(q.startswith("mcp-servers-differ") for q in there):
        warn.append("MCP project key differs from cwd only by case: local MCP servers will not load")
    if rep["ssh_config"].get("unguarded"):
        warn.append("ssh config has macOS-only options (UseKeychain): ssh here exits 255; "
                    "put 'IgnoreUnknown UseKeychain' at the top")
    if (rep["stdout_encoding"] or "").lower() not in ("utf-8", "utf8"):
        warn.append("stdout is not UTF-8: set PYTHONIOENCODING=utf-8 or reconfigure")
    rep["warnings"] = warn
    return out(rep, 0)


# ---------- automode ----------

PRESETS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "automode_presets.json")
TAG_RX = re.compile(r"^\[qw:([a-z0-9-]+)\] ")


def automode_values(home, sets):
    vals = {"date": time.strftime("%Y-%m-%d"), "people": "The owner"}
    p = os.path.join(home, "automode.json") if home else None
    if p and os.path.isfile(p):
        with open(p, "r", encoding="utf-8") as f:
            vals.update(json.load(f))
    for s in sets or []:
        k, _, v = s.partition("=")
        vals[k.strip()] = v.strip()
    return {k: ", ".join(v) if isinstance(v, list) else str(v) for k, v in vals.items() if v not in (None, "", [])}


def automode_rules(presets, names, vals, extra):
    """Return ([(tag, text)], skipped). names may hold 'all'; opt-in presets need naming."""
    pre = presets["presets"]
    chosen = []
    for n in names:
        if n == "all":
            chosen += [k for k, v in pre.items() if not v.get("opt_in") and k not in chosen]
        elif n not in pre:
            raise ValueError(n)
        elif n not in chosen:
            chosen.append(n)
    rules, skipped = [], {}
    for n in chosen:
        miss = [k for k in pre[n].get("needs", []) if k not in vals]
        if miss:
            skipped[n] = miss
            continue
        rules.append((n, pre[n]["rule"].format(**vals)))
    for i, t in enumerate(extra or []):
        rules.append(("rule" if i == 0 else "rule%d" % (i + 1), t))
    if rules:
        try:
            rules.insert(0, ("preamble", presets["preamble"].format(**vals)))
        except KeyError:
            pass
    return [(tag, "[qw:%s] %s" % (tag, text)) for tag, text in rules], skipped


def read_settings(path):
    if not os.path.isfile(path):
        return {}, "\n"
    with open(path, "rb") as f:
        raw = f.read()
    eol = "\r\n" if b"\r\n" in raw else "\n"
    return json.loads(raw.decode("utf-8-sig") or "{}"), eol


def write_settings(path, data, eol):
    if os.path.isfile(path):
        backup = "%s.bak-%s" % (path, time.strftime("%Y%m%d-%H%M%S"))
        shutil.copy2(path, backup)
    else:
        backup = None
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    with open(path, "wb") as f:
        f.write(text.replace("\n", eol).encode("utf-8"))
    return backup


def cmd_automode(args):
    path = os.path.expanduser(args.settings)
    settings, eol = read_settings(path)
    am = settings.get("autoMode") or {}
    current = list(am.get("allow") or [])
    with open(PRESETS_FILE, "r", encoding="utf-8") as f:
        presets = json.load(f)
    vals = automode_values(os.environ.get("QUIRKWRIGHT_HOME") or os.path.expanduser("~/.quirkwright"), args.set)
    if args.action == "list":
        return out({"settings": path, "values": vals,
                    "presets": {k: {"needs": v.get("needs", []), "opt_in": bool(v.get("opt_in"))}
                                for k, v in presets["presets"].items()},
                    "current_rules": current,
                    "qw_rules": [r for r in current if TAG_RX.match(r)]})
    if args.action == "revert":
        keep = [r for r in current if not TAG_RX.match(r)]
        removed = [r for r in current if TAG_RX.match(r)]
        new = keep
        report = {"removed": removed}
    else:
        if not args.presets and not args.rule:
            return out({"ok": False, "error": "name presets (or all) or give --rule"}, 2)
        try:
            rules, skipped = automode_rules(presets, args.presets, vals, args.rule)
        except ValueError as e:
            return out({"ok": False, "error": "unknown preset", "preset": str(e),
                        "presets": list(presets["presets"])}, 2)
        tags = {t for t, _ in rules}
        kept = [r for r in current if not (TAG_RX.match(r) and TAG_RX.match(r).group(1) in tags)]
        if "$defaults" not in kept:
            kept.insert(0, "$defaults")
        new = kept + [text for _, text in rules]
        report = {"added": [t for t, text in rules if text not in current],
                  "updated": [t for t, text in rules if text not in current and any(
                      TAG_RX.match(r) and TAG_RX.match(r).group(1) == t for r in current)],
                  "unchanged": [t for t, text in rules if text in current],
                  "missing": skipped}
    report.update({"settings": path, "allow_after": new, "changed": new != current})
    if args.apply and new != current:
        settings.setdefault("autoMode", {})["allow"] = new
        report["backup"] = write_settings(path, settings, eol)
        report["written"] = True
        report["note"] = "new sessions read the rules; this one keeps its old ones"
    else:
        report["written"] = False
        if new != current:
            report["note"] = "dry run: add --apply to write"
    return out(report)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="qw.py", description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="byte damage in files: carriage returns, control bytes, BOM, trailing spaces")
    c.add_argument("files", nargs="+")
    c.add_argument("--expect-eol", choices=("lf", "crlf"))
    p = sub.add_parser("pid", help="real Windows process ids whose command line matches a pattern")
    p.add_argument("pattern")
    p.add_argument("--all", action="store_true", help="include wait loops and monitors")
    w = sub.add_parser("wait", help="wait for a success line or a new failure line in a log, with a deadline")
    w.add_argument("log")
    w.add_argument("--done", required=True)
    w.add_argument("--fail", required=True)
    w.add_argument("--deadline", type=float, required=True)
    w.add_argument("--interval", type=float, default=5.0)
    w.add_argument("--new-only", action="store_true", help="ignore done lines already in the log")
    h = sub.add_parser("hidden-run", help="run a command on a hidden desktop so windows never steal focus")
    h.add_argument("--timeout", type=float, help="kill the command's process tree after S seconds")
    h.add_argument("--log", help="append the command's stdout and stderr here (default: stderr)")
    h.add_argument("command", nargs=argparse.REMAINDER)
    d = sub.add_parser("doctor", help="the running Claude Code and the quirks it still has, shell tools, paths, ssh config")
    d.add_argument("--plugin")
    d.add_argument("--claude-code", metavar="VERSION", help="list the quirks of this version, not of the running one")
    d.add_argument("--ssh-config", help="ssh config to check (default ~/.ssh/config)")
    a = sub.add_parser("automode", help="add, preview or remove Claude Code auto mode allow rules (run by the owner)")
    a.add_argument("action", choices=("list", "plan", "apply", "revert"))
    a.add_argument("presets", nargs="*", help="preset names, or all (opt-in presets must be named)")
    a.add_argument("--rule", action="append", help="an extra prose rule (repeatable)")
    a.add_argument("--set", action="append", help="value for a placeholder, key=value (repeatable)")
    a.add_argument("--settings", default="~/.claude/settings.json")
    a.add_argument("--apply", action="store_true", help="write the change (apply and revert are dry runs without it)")
    args = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    return {"check": cmd_check, "pid": cmd_pid, "wait": cmd_wait, "doctor": cmd_doctor,
            "hidden-run": cmd_hidden_run, "automode": cmd_automode}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
