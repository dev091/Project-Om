"""Tests for the operational-record query tool.

These run against a synthetic manifest, not the real one. `state.json` is not
on `main` at all -- it lives on a cycle branch -- so a test that read the real
file would pass or fail depending on which branch it ran from. The fixture
also lets a case assert on a team that is deliberately absent from the
registry, which is the condition the tool exists to surface.
"""

from __future__ import annotations

import io
import json
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import om_state  # noqa: E402

BIG_OUTPUT = "x" * 12000

MANIFEST = {
    "manifest_revision": 410,
    "updated_at": "2026-09-17T02:53:00Z",
    "tasks": [
        {
            "task_id": "t-done",
            "agent_id": "chemistry_molecular::literature_reviewer",
            "status": "completed",
            "finished_at": "2026-09-12T11:37:42Z",
            "execution_reference": "/root/c51_water_sources",
            "output": BIG_OUTPUT,
            "provenance": {"noise": "y" * 5000},
        },
        {
            "task_id": "t-failed",
            "agent_id": "chemistry_molecular::skeptic_red_team",
            "status": "failed",
            "finished_at": "2026-09-12T12:00:00Z",
            "execution_reference": None,
            "output": None,
        },
        {
            "task_id": "t-queued",
            "agent_id": "metrology_verification::reproducibility_reviewer",
            "status": "queued",
            "finished_at": None,
            "execution_reference": None,
        },
        {
            # The finding: ran, has a real runtime, absent from the registry.
            "task_id": "t-undeclared",
            "agent_id": "systems_control_engineering::principal_investigator",
            "status": "completed",
            "finished_at": "2026-09-12T11:18:55Z",
            "execution_reference": "/root/c51_brahma_readiness",
            "output": "readiness audit",
        },
    ],
}

REGISTRY = """version: 0.1
teams:
  - id: chemistry_molecular
    domains: [chemistry]
  - id: metrology_verification
    domains: [metrology]
"""


class ToolTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = TemporaryDirectory()
        root = Path(self._tmp.name)
        state = root / "state.json"
        state.write_text(json.dumps(MANIFEST), encoding="utf-8")
        registry = root / "council.yaml"
        registry.write_text(REGISTRY, encoding="utf-8")
        self._saved = (om_state.STATE, om_state.REGISTRY)
        om_state.STATE, om_state.REGISTRY = state, registry
        self.addCleanup(self._restore)

    def _restore(self):
        om_state.STATE, om_state.REGISTRY = self._saved
        self._tmp.cleanup()

    def run_tool(self, *argv):
        """Return (stdout, stderr, exit_code)."""
        out, err, code = io.StringIO(), io.StringIO(), 0
        try:
            with redirect_stdout(out), redirect_stderr(err):
                om_state.main(list(argv))
        except SystemExit as exit_signal:
            code = exit_signal.code if isinstance(exit_signal.code, int) else 1
        return out.getvalue(), err.getvalue(), code


class SummaryTests(ToolTestCase):
    def test_summary_reports_every_status_and_the_revision(self):
        out, _, code = self.run_tool("summary")
        self.assertEqual(code, 0)
        self.assertIn("manifest revision 410", out)
        for status in ("completed", "failed", "queued"):
            self.assertIn(status, out)

    def test_summary_marks_a_team_the_registry_does_not_declare(self):
        out, _, _ = self.run_tool("summary")
        undeclared_line = next(
            line for line in out.splitlines()
            if "systems_control_engineering" in line
        )
        self.assertIn("NOT DECLARED", undeclared_line)

    def test_a_declared_team_is_not_marked(self):
        out, _, _ = self.run_tool("summary")
        declared_line = next(
            line for line in out.splitlines()
            if line.strip().startswith("chemistry_molecular")
        )
        self.assertNotIn("NOT DECLARED", declared_line)


class LeanRowTests(ToolTestCase):
    def test_a_listing_never_carries_the_output_field(self):
        """The whole point: `output` is 56% of the real file."""
        for argv in (("team", "chemistry_molecular"), ("status", "completed")):
            with self.subTest(argv=argv):
                out, _, _ = self.run_tool(*argv)
                for line in out.splitlines():
                    row = json.loads(line)
                    self.assertNotIn("output", row)
                    self.assertNotIn("provenance", row)

    def test_a_listing_stays_small_against_a_large_manifest(self):
        out, _, _ = self.run_tool("team", "chemistry_molecular")
        # Two matching tasks, one carrying 12k chars of output plus 5k of
        # provenance. A listing that leaked either would blow past this.
        self.assertLess(len(out), 1000)

    def test_limit_is_honoured_and_the_true_count_is_reported(self):
        out, err, _ = self.run_tool("team", "chemistry_molecular", "--limit", "1")
        self.assertEqual(len(out.strip().splitlines()), 1)
        self.assertIn("2 rows", err)

    def test_status_filter_narrows_within_a_team(self):
        out, _, _ = self.run_tool(
            "team", "chemistry_molecular", "--status", "failed"
        )
        rows = [json.loads(line) for line in out.splitlines()]
        self.assertEqual([r["task_id"] for r in rows], ["t-failed"])


class TaskTests(ToolTestCase):
    def test_task_omits_output_and_says_what_it_cost(self):
        out, err, _ = self.run_tool("task", "t-done")
        record = json.loads(out)
        self.assertNotIn("output", record)
        self.assertIn("provenance", record)  # only `output` is dropped
        self.assertIn("12,000 chars", err)

    def test_task_without_output_prints_no_omission_note(self):
        _, err, _ = self.run_tool("task", "t-failed")
        self.assertNotIn("omitted", err)

    def test_an_unknown_task_id_fails_rather_than_returning_nothing(self):
        _, _, code = self.run_tool("task", "no-such-task")
        self.assertNotEqual(code, 0)


class OutputTests(ToolTestCase):
    def test_output_truncates_by_default(self):
        out, err, _ = self.run_tool("output", "t-done")
        self.assertLess(len(out), 5000)
        self.assertIn("truncated", err)

    def test_full_returns_everything_and_says_nothing_was_cut(self):
        out, err, _ = self.run_tool("output", "t-done", "--full")
        self.assertIn(BIG_OUTPUT, out)
        self.assertNotIn("truncated", err)

    def test_a_task_with_no_output_fails_rather_than_printing_empty(self):
        _, _, code = self.run_tool("output", "t-failed")
        self.assertNotEqual(code, 0)


class UndeclaredTests(ToolTestCase):
    def test_undeclared_names_the_team_its_runtime_and_exits_nonzero(self):
        out, _, code = self.run_tool("undeclared")
        self.assertIn("systems_control_engineering", out)
        self.assertIn("/root/c51_brahma_readiness", out)
        self.assertNotEqual(code, 0, "an undeclared team must fail the check")

    def test_undeclared_passes_when_the_registry_covers_everything(self):
        om_state.REGISTRY.write_text(
            REGISTRY + "  - id: systems_control_engineering\n    domains: [x]\n",
            encoding="utf-8",
        )
        out, _, code = self.run_tool("undeclared")
        self.assertEqual(code, 0)
        self.assertIn("every observed team is declared", out)


class SafetyTests(ToolTestCase):
    def test_a_missing_manifest_fails_loudly(self):
        om_state.STATE.unlink()
        _, _, code = self.run_tool("summary")
        self.assertNotEqual(code, 0)

    def test_the_tool_never_writes_to_the_manifest(self):
        before = om_state.STATE.read_bytes()
        for argv in (
            ("summary",),
            ("team", "chemistry_molecular"),
            ("status", "queued"),
            ("task", "t-done"),
            ("output", "t-done", "--full"),
            ("undeclared",),
        ):
            self.run_tool(*argv)
        self.assertEqual(om_state.STATE.read_bytes(), before)

    def test_team_of_tolerates_a_record_with_no_agent_id(self):
        self.assertEqual(om_state.team_of({}), "")
        self.assertEqual(om_state.team_of({"agent_id": "malformed"}), "")


if __name__ == "__main__":
    unittest.main()
