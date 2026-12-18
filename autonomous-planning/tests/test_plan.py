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
