import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "hooks"))
import guards  # noqa: E402


class KillTests(unittest.TestCase):
    def test_blocks_image_kills(self):
        for cmd in ("taskkill /F /IM python.exe", "taskkill //F //IM node.exe",
                    "Stop-Process -Name python -Force", "pkill -f python3", "killall node"):
            self.assertIsNotNone(guards.kill_verdict(cmd), cmd)

    def test_allows_pid_kills(self):
        for cmd in ("taskkill /F /PID 9520", "Stop-Process -Id 9520", "kill 1234", "echo python"):
            self.assertIsNone(guards.kill_verdict(cmd), cmd)


class ShippedHooks(unittest.TestCase):
    def test_kill_and_check_are_on(self):
        import json
        with open(os.path.join(HERE, "..", "hooks", "hooks.json")) as f:
            data = json.load(f)
        cmds = [h["command"] for ev in data["hooks"].values() for m in ev for h in m["hooks"]]
        self.assertTrue(any(c.endswith(" kill") for c in cmds))
        self.assertTrue(any(c.endswith(" check") for c in cmds))
        self.assertEqual(len(cmds), 2)

    def test_an_old_copy_of_the_heredoc_hook_stays_silent(self):
        # hooks.example.json offered it until 0.4.4; someone's own hooks.json may still call it
        import subprocess
        r = subprocess.run([sys.executable, guards.__file__, "heredoc"], input='{"tool_input": {"command": "cat <<E > a.py"}}',
                           capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout, r.stderr), (0, "", ""))


if __name__ == "__main__":
    unittest.main()
