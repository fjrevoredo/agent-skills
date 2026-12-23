import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Pilot(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "pilot plan.md"
        self.original = (ROOT / "assets/plan.md").read_text(encoding="utf-8")
        self.write(self.original)
        self.state = self.cli("validate")

    def write(self, text):
        self.path.write_text(text, encoding="utf-8")

    def cli(self, command, *args, fail=False):
        before = self.path.read_bytes()
        p = subprocess.run([sys.executable, ROOT / "scripts/plan.py", command, self.path, *args],
                           capture_output=True, text=True)
        if fail:
            self.assertNotEqual(p.returncode, 0)
            self.assertNotIn("Traceback", p.stderr)
            self.assertEqual(before, self.path.read_bytes())
            return
        self.assertEqual(p.returncode, 0, p.stderr)
        self.state = json.loads(p.stdout)
        return self.state

    def record(self, *args, fail=False):
        return self.cli("record", self.state["revision"], *args, fail=fail)

    def test_recover_is_read_only(self):
        self.record("start", "A")
        self.record("retry", "A", "inspect input")
        before = self.path.read_bytes()
        brief = self.cli("recover")
        self.assertEqual(self.path.read_bytes(), before)
        self.assertEqual(brief["active"], "A")
        self.assertEqual(brief["repairs"]["A"]["remaining"], 1)

    def test_graph(self):
        for bad in [self.original.replace("v1", "manual-planning"),
                    self.original.replace("[]", '["C"]', 1),
                    self.original.replace("[]", '["missing"]', 1),
                    self.original.replace('"goal":', '"goal":"x","goal":'),
                    self.original + "- {"]:
            self.write(bad)
            self.cli("validate", fail=True)

    def test_release_and_reopen(self):
        self.record("start", "C", fail=True)
        for key in "ABC":
            self.record("start", key)
            self.record("pass", key, "", fail=True)
            self.record("pass", key, "observed " + key)
        self.assertEqual(self.state["state"], "verify")
        self.cli("close", self.state["revision"], "integrated")
        self.assertEqual(self.state["state"], "closed")
        self.record("invalidate", "A", "changed source")
        self.assertEqual(list(self.state["passed"]), ["B"])
        self.assertIsNone(self.state["final"])
        self.record("start", "A")
        self.record("pass", "A", "new proof")
        self.assertEqual(self.state["ready"], ["C"])
        self.cli("close", self.state["revision"], "stale", fail=True)

    def test_blocked(self):
        self.record("start", "A")
        self.record("hold", "A", "access", "needs owner")
        self.assertEqual(self.state["ready"], ["B"])
        self.record("start", "B")
        self.record("decide", "B", "A4", "printer", "Letter", "local", "printer changes")
        self.record("pass", "B", "sample checked")
        self.assertEqual(self.state["state"], "blocked")
        self.assertEqual(self.state["decisions"][0]["choice"], "A4")
        self.assertEqual(self.state["hold_counts"], {"access": 1})
        self.record("resolve", "A", "access verified")
        self.assertEqual(self.state["ready"], ["A"])

    def test_resume_budget(self):
        self.record("start", "A")
        self.record("retry", "A", "encoding")
        self.record("retry", "A", "Encoding", fail=True)
        self.record("retry", "A", "delimiter")
        self.record("hold", "A", "wait", "quota refresh")
        self.record("resolve", "A", "available")
        self.record("start", "A")
        self.record("retry", "A", "new idea", fail=True)
        self.record("measure", "prompts", "2")
        self.record("measure", "prompts", "1")
        self.assertEqual(self.cli("brief")["measured"], {"prompts": 3})

    def test_stale(self):
        rev = self.state["revision"]
        self.record("start", "A")
        self.cli("record", rev, "pass", "A", "bad", fail=True)
        self.write(self.path.read_text(encoding="utf-8").replace("Topic inventory", "Fewer topics"))
        self.cli("brief", fail=True)

    def test_all_ordered_four_node_graphs(self):
        # A separate oracle propagates changed nodes in topological order.
        import importlib.util
        spec = importlib.util.spec_from_file_location("pilot", ROOT / "scripts/plan.py")
        pilot = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pilot)
        keys = "ABCD"
        edges = [(x, y) for x in keys for y in keys if x < y]
        for mask in range(64):
            tasks = {k: dict(result=k, check=k, needs=[]) for k in keys}
            for bit, (src, dst) in enumerate(edges):
                if mask & (1 << bit):
                    tasks[dst]["needs"].append(src)
            contract = dict(goal="g", limits="l", authority="a", final_check="f", tasks=tasks)
            base = pilot.HEADER + json.dumps(contract) + pilot.LEDGER
            stamp = pilot.parse(base)[3]

            def event(action, **kw):
                return "- " + json.dumps(dict(action=action, plan=stamp, time="2026-01-01T00:00:00Z", **kw)) + "\n"

            for key in keys:
                base += event("start", id=key) + event("pass", id=key, evidence="checked")
            for changed in keys:
                state = pilot.replay(base + event("invalidate", id=changed, reason="edit"))
                clean = set()
                for key in keys:
                    if key != changed and clean.issuperset(tasks[key]["needs"]):
                        clean.add(key)
                self.assertEqual(set(state["passed"]), clean)
                self.assertEqual(state["ready"], [changed])

    def finish(self, keys="ABC"):
        for key in keys:
            self.record("start", key)
            self.record("pass", key, "verified")

    def test_final_acceptance_and_superseded_receipt(self):
        self.finish()
        self.record("hold", "FINAL", "approval", "visual acceptance")
        self.assertEqual(self.cli("brief")["state"], "prepared")
        self.cli("close", self.state["revision"], "premature", fail=True)
        self.record("resolve", "FINAL", "owner accepted")
        self.cli("close", self.state["revision"], "prior receipt")
        self.record("measure", "exchanges", "1")
        self.record("start", "A", fail=True)
        self.record("invalidate", "A", "changed source")
        self.record("resolve", "FINAL", "early", fail=True)
        self.finish("AC")
        self.assertEqual(self.cli("brief")["superseded"], ["prior receipt"])
        self.assertEqual(self.state["state"], "prepared")
        self.cli("close", self.state["revision"], "premature", fail=True)
        self.record("resolve", "FINAL", "replacement accepted")
        self.cli("close", self.state["revision"], "verified")
        self.assertEqual(self.state["state"], "closed")

    def test_restart_context(self):
        self.record("decide", "PLAN", "A4", "owner", "letter", "request", "scope")
        self.record("start", "A")
        self.assertEqual(self.state["ready"], [])
        self.assertEqual(self.state["active_since"], self.state["last_event"]["time"])
        self.record("start", "B", fail=True)
        self.record("decide", "A", "stream", "size", "batch", "local", "sort")
        self.record("invalidate", "B", "layout")
        self.assertEqual(self.state["active"], "A")
        self.assertFalse(self.state["decisions"][1]["stale"])
        self.record("invalidate", "A", "schema")
        self.assertIsNone(self.state["active_since"])
        self.assertTrue(all(d["stale"] for d in self.state["decisions"]))
        self.assertEqual(self.state["invalidated"]["C"], "schema")
        self.assertEqual(self.state["last_event"]["sequence"], 5)
        self.finish("A")
        self.assertNotIn("A", self.state["invalidated"])

    def test_successor_budget_and_new_cycle(self):
        self.write(self.original.replace('"needs": []', '"prior_retries":["h1"],"needs":[]', 1))
        self.cli("validate")
        self.record("start", "A")
        self.record("retry", "A", "h1", fail=True)
        self.record("retry", "A", "h2")
        self.record("invalidate", "A", "still failing")
        self.record("start", "A")
        self.record("retry", "A", "h3", fail=True)
        self.record("pass", "A", "fixed")
        self.record("invalidate", "A", "new data")
        self.record("start", "A")
        self.record("retry", "A", "h3")
        self.assertEqual(self.state["retries"]["A"], ["h3"])

    def test_action_contract(self):
        p = subprocess.check_output([sys.executable, ROOT / "scripts/plan.py", "--actions"])
        self.assertEqual(set(json.loads(p)), set("start pass retry hold resolve invalidate decide measure close".split()))
        self.finish("A")
        self.record("change", "A", "edit", fail=True)
        self.record("hold", "A", "approval", "late", fail=True)
        self.record("hold", "B", "other", "bad", fail=True)
        self.record("resolve", "B", "no", fail=True)
        self.record("hold", "B", "wait", "timer")
        self.record("hold", "B", "wait", "again", fail=True)
        for args in [("retry","B","idea"), ("pass","B","proof"),
                     ("decide","B","x","y","z","a","b"), ("start","FINAL"),
                     ("measure","time","1"), ("measure","prompts","-1"),
                     ("measure","prompts","٢")]:
            self.record(*args, fail=True)

    def test_template_and_cli(self):
        self.write(self.original.rstrip())
        self.cli("validate")
        self.record("start", "A")
        self.record("pass", "A", "--", "--strict")
        self.assertEqual(self.state["passed"]["A"], "--strict")
        self.assertNotIn(b"\r", self.path.read_bytes())
        for bad in [self.original.replace('"A":', '"FINAL":'),
                    self.original.replace("[]", '["A"]', 1),
                    self.original.replace('"goal":', '"extra":"x","goal":'),
                    self.original.replace('"needs":', '"prior_retries":["a","b","c"],"needs":', 1),
                    self.original + "\n## Approval Gate\nPending\n",
                    "# Implementation plan\nPlan Format: manual-planning v2.1.0\n## Resume\n"]:
            self.write(bad)
            self.cli("validate", fail=True)
        p = subprocess.run([sys.executable, ROOT / "scripts/plan.py", "brief", self.path.with_suffix(".missing")],
                           capture_output=True)
        self.assertEqual(p.returncode, 3)

    def test_eval_inputs_and_resume(self):
        folder = ROOT / "evals"
        cases = json.loads((folder / "evals.json").read_text(encoding="utf-8"))["evals"]
        self.assertEqual(len(cases), 8)
        states = {}
        for case in cases:
            self.assertTrue(case["files"] and case["expected_output"])
            for name in case["files"]:
                data = (folder / name).read_text(encoding="utf-8")
                self.assertTrue(data.strip())
                if name.endswith(".md"):
                    self.write(data)
                    states[name] = self.cli("brief")
        self.assertEqual(states["published.md"]["state"], "closed")
        self.assertIn("R-1", states["published.md"]["final"])
        self.assertEqual(len(states["retries.md"]["retries"]["A"]), 2)
        self.assertEqual(states["uncertain.md"]["state"], "prepared")

    def test_link_write_rejected(self):
        target = self.path
        self.path = target.with_name("link.md")
        try:
            self.path.symlink_to(target)
        except OSError as exc:
            self.skipTest(str(exc))
        self.record("start", "A", fail=True)
        self.assertTrue(self.path.is_symlink())

    def test_unknown_legacy_event(self):
        self.record("start", "A")
        self.write(self.path.read_text(encoding="utf-8").replace('"start"', '"change"'))
        self.cli("brief", fail=True)
