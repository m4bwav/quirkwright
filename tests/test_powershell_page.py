"""The rows of references/powershell.md, run on this computer's PowerShell versions. A row that fails here was fixed upstream (or
is wrong): give it the version, as AGENTS.md says."""
# harvestwright: sickn33-agentic-awesome-skills https://github.com/sickn33/agentic-awesome-skills tier - 2026-12-23
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

SHELLS = [s for s in ("pwsh", "powershell") if shutil.which(s)] if sys.platform == "win32" else []
ARGV = "import json,os,sys;open(os.environ['ARGV_OUT'],'w').write(json.dumps(sys.argv[1:]))"
AT = "2026-01-02T03:04:05.120+09:00"


@unittest.skipUnless(SHELLS, "needs PowerShell on Windows")
class PowerShellPage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.argv = os.path.join(self.tmp.name, "argv.json")
        self.env = {**os.environ, "ARGV_OUT": self.argv, "PY": sys.executable, "SHOW": self.file("show.py", ARGV)}

    def file(self, name, text):
        path = os.path.join(self.tmp.name, name)
        with open(path, "w", encoding="ascii", newline="\r\n") as f:
            f.write(text)
        return path

    def script(self, shell, text):
        return subprocess.run([shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", self.file("x.ps1", text)],
                              capture_output=True, text=True, env=self.env, timeout=120)

    def seen(self, shell, text):
        done = self.script(shell, text)
        with open(self.argv, encoding="utf-8") as f:
            got = json.load(f)
        os.remove(self.argv)
        self.assertEqual(done.returncode, 0, done.stderr)
        return got

    def test_a_failed_program_leaves_exit_code_0(self):
        fail, ok = 'cmd /c "echo x & exit 7"', 'cmd /c "exit 0"'
        for shell in SHELLS:
            for text, want in ((fail, 0), ("$ErrorActionPreference = 'Stop'\n" + fail, 0),
                               (f"{fail} | Tee-Object t.log\n$code = $LASTEXITCODE\n{ok}\nexit $code", 7),
                               (f'{fail} | cmd /c "more"\nexit $LASTEXITCODE', 0)):
                with self.subTest(shell=shell, script=text):
                    self.env["TEMP_DIR"] = self.tmp.name
                    self.assertEqual(self.script(shell, "Set-Location $env:TEMP_DIR\n" + text).returncode, want)
        if "pwsh" in SHELLS:
            stop = "$ErrorActionPreference = 'Stop'; $PSNativeCommandUseErrorActionPreference = $true\n"
            self.assertEqual(self.script("pwsh", stop + fail + "\nexit 0").returncode, 1)

    def test_select_first_loses_the_code_and_a_variable_keeps_it(self):
        self.env["MANY"] = self.file("many.py", "import sys\nfor i in range(200): print('line', i)\nsys.exit(int(sys.argv[1]))")
        ok = 'cmd /c "exit 0"\n'
        for shell in SHELLS:
            for code in (7, 0):
                with self.subTest(shell=shell, code=code):
                    done = self.script(shell, f"{ok}$out = & $env:PY $env:MANY {code}; $code = $LASTEXITCODE\n$out | Select-Object -First 5\nexit $code")
                    self.assertEqual((done.returncode, len(done.stdout.split("\n")) - 1), (code, 5), done.stderr)
        if "pwsh" in SHELLS:  # 5.1 gives 7 or -1 at random, so only 7 can be held to a number
            self.assertEqual(self.script("pwsh", ok + "& $env:PY $env:MANY 7 | Select-Object -First 5\nexit $LASTEXITCODE").returncode, 0)

    def test_command_turns_every_failure_into_1(self):
        for shell in SHELLS:
            for text, want in (('cmd /c "exit 7"', 1), ('cmd /c "exit 7"; exit $LASTEXITCODE', 7)):
                with self.subTest(shell=shell, command=text):
                    self.assertEqual(subprocess.run([shell, "-NoProfile", "-Command", text], timeout=120).returncode, want)

    def test_start_process_splits_a_list(self):
        for shell in SHELLS:
            with self.subTest(shell=shell):
                start = "Start-Process $env:PY -Wait -NoNewWindow -ArgumentList "
                got = self.seen(shell, start + "('\"' + $env:SHOW + '\"'), 'a b', 'q\"x'")
                self.assertEqual([x.strip() for x in got], ["a", "b", "qx"])  # 5.1 leaves a space at the end
                self.assertEqual(self.seen(shell, start + "('\"' + $env:SHOW + '\" \"a b\" \"q\\\"x\"')"), ["a b", 'q"x'])

    def test_a_direct_call_keeps_quotes_in_7_only(self):
        for shell in SHELLS:
            with self.subTest(shell=shell):
                got = self.seen(shell, "$list = $env:SHOW, 'a b', '', '{\"a\": 1}'\n& $env:PY @list")
                self.assertEqual(got, ["a b", "", '{"a": 1}'] if shell == "pwsh" else ["a b", "{a: 1}"])

    def test_json_times_and_depth(self):
        back = "'{\"t\":\"%s\"}' | ConvertFrom-Json%s | ConvertTo-Json -Compress\n"
        for shell in SHELLS:
            with self.subTest(shell=shell):
                out = self.script(shell, back % (AT, "") + "@{a=@{b=@{c=@{d=1}}}} | ConvertTo-Json -Compress -WarningAction SilentlyContinue\n"
                                  "@{a=@{b=@{c=@{d=1}}}} | ConvertTo-Json -Compress -Depth 20\n@(7) | ConvertTo-Json\n"
                                  "ConvertTo-Json -Compress -InputObject @(7)\n"
                                  "$l = New-Object 'System.Collections.Generic.List[object]'; $l.Add(7); ConvertTo-Json -Compress -InputObject $l.ToArray()\n"
                                  "try { ConvertTo-Json -InputObject @($l) -ErrorAction Stop } catch { 'refused' }\n"
                                  "if ($PSVersionTable.PSVersion -ge [version]'7.5') { " + back.strip() % (AT, " -DateKind String") + " }").stdout.split("\n")
                self.assertEqual(AT in out[0], shell != "pwsh")
                self.assertNotIn('"d":1', out[1])
                self.assertEqual(out[2:7], ['{"a":{"b":{"c":{"d":1}}}}', "7", "[7]", "[7]", "refused"])
                self.assertTrue(not out[7] or AT in out[7], out)


if __name__ == "__main__":
    unittest.main()
