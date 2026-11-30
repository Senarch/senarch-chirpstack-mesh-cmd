"""config (205) and set-heartbeat (159): catalog entries, usage text and argument checking.

Stdlib only, no border needed:  python3 -m unittest discover -s tests
"""
import importlib.machinery
import importlib.util
import os
import subprocess
import sys
import unittest

sys.dont_write_bytecode = True
_SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mesh-cmd")
_loader = importlib.machinery.SourceFileLoader("mesh_cmd", _SCRIPT)
_spec = importlib.util.spec_from_loader("mesh_cmd", _loader)
mesh = importlib.util.module_from_spec(_spec)
_loader.exec_module(mesh)


def run(*argv):
    return subprocess.run([sys.executable, _SCRIPT, *argv], capture_output=True, text=True)


class ConfigHeartbeat(unittest.TestCase):
    def test_catalog_has_159_and_205(self):
        cat = {c["name"]: c for c in mesh.load_catalog()}
        self.assertEqual(cat["set-heartbeat"]["type"], 159)
        p = cat["set-heartbeat"]["params"][0]
        self.assertEqual((p["min"], p["max"]), (10, 30))
        self.assertEqual(cat["config"]["type"], 205)
        self.assertEqual(cat["config"]["params"], [])

    def test_usage_lists_them(self):
        out = run("--help").stdout
        self.assertIn("set-heartbeat <relay_id> <min>", out)
        self.assertIn("run config 11223344", out)

    def test_heartbeat_range(self):
        for bad in ("9", "31", "0", "-10"):
            r = run("set-heartbeat", "11223344", bad)
            self.assertNotEqual(r.returncode, 0, bad)
            self.assertIn("10-30", r.stderr + r.stdout, bad)

    def test_heartbeat_must_be_a_number(self):
        r = run("set-heartbeat", "11223344", "ten")
        self.assertEqual(r.returncode, 2)

    def test_config_reply_parses_into_fields(self):
        text = "hop=2 du=on sf=6 hb=10m fr=off lwo=off jl=4 edc=off dev=26000000/7,ab000000/8 join=-"
        f = mesh.reply_fields(text)
        self.assertEqual(f["hb"], "10m")
        self.assertEqual(f["dev"], "26000000/7,ab000000/8")
        self.assertEqual(f["join"], "-")


if __name__ == "__main__":
    unittest.main()
