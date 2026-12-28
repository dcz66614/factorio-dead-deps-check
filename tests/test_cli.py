import json, subprocess, sys, tempfile, unittest
from pathlib import Path
EST = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EST / "src"))
import factorio_dead_deps_check as c
U = {"live-mod", "old-mod", "ver-mod", "Krastorio2"}
R = {"live-mod": [["1.2.0", "2.1"]], "old-mod": [["3.0.0", "1.1"]],
     "ver-mod": [["1.0.0", "2.1"]], "Krastorio2": [["2.0.0", "2.1"]]}
def cls(raw, **kw):
    return c.classify({"name": "self", "entries": [raw]}, U, R, **kw)
class T(unittest.TestCase):
    def test_absent(self): self.assertEqual(cls("? gone")["class"], "F")
    def test_live(self): self.assertEqual(cls("? live-mod")["class"], "N")
    def test_dead_version(self): self.assertEqual(cls("? old-mod")["class"], "F")
    def test_incompat_ignores_version(self): self.assertEqual(cls("! live-mod >= 9.9")["class"], "N")
    def test_hidden(self): self.assertEqual(cls("(?) gone")["class"], "F")
    def test_recycler_default_live(self): self.assertEqual(cls("? recycler")["class"], "N")
    def test_recycler_frozen_dead(self): self.assertEqual(cls("? recycler", builtins=c.FROZEN_BUILTINS)["class"], "F")
    def test_case(self):
        self.assertEqual(cls("? krastorio2")["class"], "F")
        self.assertEqual(cls("? krastorio2", case_insensitive=True)["class"], "N")
    def test_version_constraint(self):
        self.assertEqual(cls("? ver-mod >= 2.0")["class"], "F")
        self.assertEqual(cls("? ver-mod >= 1.0")["class"], "N")
    def test_hard_ignored(self): self.assertEqual(cls("gone")["entries"], [])
    def test_unknown_fail_closed(self):
        u = c.classify({"name": "s", "entries": ["? live-mod"]}, U, {})
        self.assertEqual(u["class"], "U")
    def test_space_name(self): self.assertEqual(c.parse_entry("? Faster Concrete Removal >= 1.0")["target"], "Faster Concrete Removal")
    def test_recommended_not_F(self):
        u = cls("+ gone"); self.assertEqual(u["class"], "N"); self.assertEqual(len(u["recommended"]), 1)
    def test_malformed_unparsed_not_dead(self):
        for s in ["? mod >= abc", "? mod != 1.0", "?", "? mod >= 1.0 extra"]:
            self.assertEqual(c.classify({"name": "s", "entries": [s]}, U, R)["class"], "U", s)
    def test_builtin_version(self):
        self.assertEqual(cls("? base >= 99")["class"], "N")  # assumed satisfied, disclosed
        self.assertEqual(cls("? base >= 99", builtin_version="2.1.0")["class"], "F")
    def test_malformed_releases_unknown(self):
        for rel in [{"live-mod": [123]}, {"live-mod": ["ab"]}, {"live-mod": [[None, "2.1"]]}]:
            self.assertEqual(c.classify({"name": "s", "entries": ["? live-mod"]}, U, rel)["class"], "U")
    def test_cli_aggregate_and_timeout(self):
        snap = {"universe": sorted(U), "releases": R,
                "units": [{"name": "a", "entries": ["? gone"]}, {"name": "b", "entries": ["? live-mod"]}]}
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.json"; p.write_text(json.dumps(snap))
            r = subprocess.run([sys.executable, str(EST / "src/factorio_dead_deps_check.py"),
                                "--snapshot", str(p), "--timeout", "5"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(r.stdout)["F"], 1)
            bad = subprocess.run([sys.executable, str(EST / "src/factorio_dead_deps_check.py"),
                                  "--snapshot", str(p), "--timeout", "nan"], capture_output=True, text=True)
            self.assertNotEqual(bad.returncode, 0)
    def test_ambiguous_case_U(self):
        u=c.classify({"name":"s","entries":["? MOD"]},{"Mod","mod"},{"Mod":[["1.0","2.1"]],"mod":[["1.0","2.1"]]},case_insensitive=True)
        self.assertEqual(u["class"],"U")
    def test_malformed_release_row_U(self):
        u=c.classify({"name":"s","entries":["? live-mod"]},U,{"live-mod":[["3.0","1.1"],["bad","x"]]})
        self.assertEqual(u["class"],"U")
    def test_duplicate_prefix_and_malformed_unit_U(self):
        self.assertEqual(cls("~ ? gone")["class"],"U")
        self.assertEqual(c.classify({"name":"s","entries":"? gone"},U,R)["class"],"U")
class R4(unittest.TestCase):
    def run_cli(self, snap, *args):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.json"; p.write_text(json.dumps(snap, ensure_ascii=False), encoding="utf-8")
            return subprocess.run([sys.executable, str(EST / "src/factorio_dead_deps_check.py"),
                                   "--snapshot", str(p), *args], capture_output=True, text=True)
    SNAP = {"universe": sorted(U), "releases": R,
            "units": [{"name": "a", "entries": ["? gone", "+ gone"]},
                      {"name": "b", "entries": ["? live-mod", "? mod >= abc"]},
                      {"name": "c", "entries": ["? old-mod"]}]}
    def test_vsat_all_ops_and_padding(self):
        self.assertTrue(c.vsat("1.2", "<", "1.10")); self.assertTrue(c.vsat("1.2.0", "<=", "1.2"))
        self.assertTrue(c.vsat("1.2", "=", "1.2.0")); self.assertTrue(c.vsat("2.0", ">=", "1.9.9"))
        self.assertTrue(c.vsat("2.0.1", ">", "2.0")); self.assertFalse(c.vsat("2.0", ">", "2.0.0"))
        self.assertTrue(c.vsat("anything", None, None)); self.assertFalse(c.vsat("x", ">=", "1.0"))
    def test_builtin_version_empty_never_false_F(self):
        self.assertEqual(cls("? base >= 99", builtin_version="")["class"], "U")
        self.assertEqual(cls("? base >= 99", builtin_version="junk")["class"], "U")
        r = self.run_cli(self.SNAP, "--builtin-version", "")
        self.assertNotEqual(r.returncode, 0)
        r = self.run_cli(self.SNAP, "--builtin-version", "2.1.0"); self.assertEqual(r.returncode, 0, r.stderr)
    def test_aggregate_exposes_unknown_unparsed(self):
        snap = {"universe": ["live-mod"], "releases": {},
                "units": [{"name": "a", "entries": ["? live-mod", "? mod >= abc", "+ gone"]}]}
        r = self.run_cli(snap); self.assertEqual(r.returncode, 0, r.stderr)
        agg = json.loads(r.stdout)
        self.assertEqual((agg["unknown_entries"], agg["unparsed_entries"], agg["recommended_entries"]), (1, 1, 1))
        self.assertEqual(agg["U"], 1)
    def test_cli_flags_mod_frozen_case(self):
        r = self.run_cli(self.SNAP, "--mod", "a"); self.assertEqual(json.loads(r.stdout)["class"], "F")
        r = self.run_cli(self.SNAP, "--mod", "missing"); self.assertNotEqual(r.returncode, 0)
        snap = {"universe": [], "releases": {}, "units": [{"name": "a", "entries": ["? recycler"]}]}
        self.assertEqual(json.loads(self.run_cli(snap).stdout)["F"], 0)
        self.assertEqual(json.loads(self.run_cli(snap, "--frozen-builtins").stdout)["F"], 1)
        snap = {"universe": ["Krastorio2"], "releases": {"Krastorio2": [["2.1.4", "2.1"]]},
                "units": [{"name": "a", "entries": ["? krastorio2"]}]}
        self.assertEqual(json.loads(self.run_cli(snap).stdout)["F"], 1)
        self.assertEqual(json.loads(self.run_cli(snap, "--case-insensitive").stdout)["F"], 0)
    def test_cli_timeout_and_bad_snapshot(self):
        for bad in ["0", "-1", "inf", "nan"]:
            self.assertNotEqual(self.run_cli(self.SNAP, "--timeout", bad).returncode, 0, bad)
        self.assertNotEqual(self.run_cli({"universe": "x"}).returncode, 0)
        self.assertNotEqual(self.run_cli({"universe": [], "releases": {}, "units": [{"name": 1}]}).returncode, 0)
    def test_utf8_snapshot(self):
        snap = {"universe": ["caf\u00e9-mod"], "releases": {"caf\u00e9-mod": [["1.0", "2.1"]]},
                "units": [{"name": "a", "entries": ["? caf\u00e9-mod"]}]}
        r = self.run_cli(snap); self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["N"], 1)

if __name__ == "__main__":
    unittest.main()
