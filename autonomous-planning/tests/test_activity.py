import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import analyze
import plan

CMD = "python autonomous-planning/scripts/plan.py brief demo-plan.md"


class SessionReport(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)

    def write(self, folder, rows):
        path = self.home / folder / "test.jsonl"
        path.parent.mkdir(parents=True)
        path.write_text("bad line\n" + "".join(json.dumps(dict(row,
            timestamp=f"2026-12-20T12:00:{i:02}Z")) + "\n" for i, row in enumerate(rows)))

    def report(self, plans=None):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            analyze.report(self.home, analyze.stamp("2026-12-19T00:00:00Z"), plans or {})
        return output.getvalue()

    def test_claude(self):
        call = dict(type="assistant", message=dict(content=[
            dict(type="tool_use", input=dict(command=CMD))]))
        user = dict(type="user", uuid="u", message=dict(content="Continue private text"))
        self.write(".claude/projects", [call, user, user,
            dict(type="user", message=dict(content="<task-notification>job")),
            dict(type="user", message=dict(content=[dict(type="tool_result")])), call])
        report = self.report()
        self.assertIn("| 1 | 1 | unknown", report)
        self.assertNotIn("private", report)
        self.assertIn("files: 1", report)

    def test_codex_archive(self):
        def message(text):
            return dict(type="response_item", payload=dict(role="user",
                        content=[dict(type="input_text", text=text)]))
        call = dict(type="response_item", payload=dict(type="custom_tool_call", input=CMD))
        rows = [call, message("Context handoff (summary)"), message("Check status"),
                message("Keep going"), call]
        for folder in (".codex/sessions", ".codex/archived_sessions"):
            self.write(folder, rows)
        self.assertEqual(self.report().count("| 2 | 1 | unknown"), 1)
        window = (analyze.stamp("2026-12-20T12:00:03Z"),
                  analyze.stamp("2026-12-20T12:00:05Z"), "closed")
        self.assertIn("| 1 | 1 | closed", self.report({"demo-plan.md": window}))

    def test_incidental_mention(self):
        self.write(".codex/sessions", [dict(type="response_item", payload=dict(
            role="user", content=[dict(type="input_text", text=CMD)]))])
        self.assertIn("No matched", self.report())


class Recovery(unittest.TestCase):
    def test_states(self):
        state = plan.replay((ROOT / "assets/plan.md").read_text())
        self.assertEqual(set(plan.recovery(state)["checks"]), {"A", "B"})
        state.update(active="A", ready=[], retries={"A": ["one", "two"]})
        result = plan.recovery(state)
        self.assertEqual(result["repairs"]["A"]["remaining"], 0)
        self.assertEqual(list(result["checks"]), ["A"])
        for status in ("blocked", "prepared", "closed", "verify"):
            state.update(active=None, state=status)
            self.assertFalse(plan.recovery(state)["checks"])
