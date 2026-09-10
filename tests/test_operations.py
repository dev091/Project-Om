from copy import deepcopy
import json
from pathlib import Path
import unittest

from src.council.operations import (
    build_initial_manifest, build_roster, execution_summary,
    record_result, record_results, record_start,
)
from src.council.registry import CouncilRegistry


ROOT = Path(__file__).resolve().parents[1]
CREATED = "2026-09-10T12:00:00+00:00"
STARTED = "2026-09-10T12:01:00+00:00"
FINISHED = "2026-09-10T12:02:00+00:00"


class OperationsTests(unittest.TestCase):
    def setUp(self):
        self.config = CouncilRegistry(ROOT / "agents/council.yaml").config
        self.backlog = {
            team["id"]: {
                "question": f"What can {team['id']} verify?",
                "desired_outcomes": ["An evidence-backed bounded research result"],
            }
            for team in self.config["teams"]
        }
        self.manifest = build_initial_manifest(self.config, self.backlog, CREATED)
        self.task = self.manifest["tasks"][0]

    def start(self, manifest=None, task=None, **overrides):
        task = task or self.task
        fields = {key: task[key] for key in ("task_id", "agent_id", "team_id", "role")}
        fields.update(run_id="test-run-1", backend="test-fixture", started_at=STARTED,
                      execution_reference="test-fixture://run-1")
        fields.update(overrides)
        return record_start(manifest or self.manifest, **fields)

    def result(self, **overrides):
        result = {key: self.task[key] for key in ("task_id", "agent_id", "team_id", "role")}
        result.update(
            run_id="test-run-1", backend="test-fixture", started_at=STARTED,
            finished_at=FINISHED, status="completed", output="A recorded test fixture result.",
            provenance={
                "execution_reference": "test-fixture://run-1", "code_revision": "fixture-revision",
                "sources": ["tests/test_operations.py"],
            },
        )
        result.update(overrides)
        return result

    def test_exact_roster_and_question_mapping(self):
        expected = {
            (team["id"], role)
            for team in self.config["teams"] for role in self.config["standard_roles"]
        }
        self.assertEqual(len(expected), 104)
        self.assertEqual(len(self.manifest["roster"]), 104)
        self.assertEqual(len({agent["agent_id"] for agent in self.manifest["roster"]}), 104)
        self.assertEqual({(a["team_id"], a["role"]) for a in self.manifest["roster"]}, expected)
        self.assertTrue(all(a["definition_status"] == "defined" for a in self.manifest["roster"]))
        for task in self.manifest["tasks"]:
            self.assertEqual(task["question"], self.backlog[task["team_id"]]["question"])
            self.assertEqual(task["desired_outcomes"], self.backlog[task["team_id"]]["desired_outcomes"])
        self.assertEqual(json.loads(json.dumps(self.manifest)), self.manifest)

    def test_definitions_and_queue_are_not_running(self):
        summary = execution_summary(self.manifest)
        self.assertEqual(summary["defined_team_count"], 13)
        self.assertEqual(summary["queued_task_count"], 104)
        self.assertEqual(summary["running_task_count"], 0)
        self.assertEqual(summary["completed_task_count"], 0)
        self.assertFalse(summary["continuous_runtime_verified"])
        self.assertTrue(all(task["started_at"] is None for task in self.manifest["tasks"]))

    def test_duplicate_definitions_and_backlog_mismatch_rejected(self):
        config = deepcopy(self.config)
        config["standard_roles"].append(config["standard_roles"][0])
        with self.assertRaisesRegex(ValueError, "duplicate standard role"):
            build_roster(config)
        config = deepcopy(self.config)
        config["teams"].append(config["teams"][0])
        with self.assertRaisesRegex(ValueError, "duplicate team"):
            build_roster(config)
        for backlog in ({}, {**self.backlog, "unknown_team": {}}):
            with self.assertRaisesRegex(ValueError, "backlog team mismatch"):
                build_initial_manifest(self.config, backlog, CREATED)

    def test_observed_start_and_completion_leave_inputs_unchanged(self):
        running = self.start()
        self.assertEqual(self.task["status"], "queued")
        self.assertEqual(execution_summary(running)["running_task_count"], 1)
        completed = record_result(running, self.result())
        self.assertEqual(running["tasks"][0]["status"], "running")
        self.assertEqual(execution_summary(completed)["completed_task_count"], 1)
        self.assertEqual(execution_summary(completed)["running_task_count"], 0)
        self.assertEqual(len(completed["tasks"][0]["output_sha256"]), 64)
        self.assertFalse(execution_summary(completed)["continuous_runtime_verified"])

    def test_invalid_lifecycle_and_duplicate_results_rejected(self):
        with self.assertRaisesRegex(ValueError, "only a running task"):
            record_result(self.manifest, self.result())
        running = self.start()
        with self.assertRaisesRegex(ValueError, "only a queued task"):
            self.start(running)
        completed = record_result(running, self.result())
        with self.assertRaisesRegex(ValueError, "duplicate results"):
            record_result(completed, self.result())
        with self.assertRaisesRegex(ValueError, "duplicate task results"):
            record_results(running, [self.result(), self.result()])

    def test_unknown_and_mismatched_role_identity_rejected(self):
        for field, value in (("role", "unknown_role"), ("team_id", "unknown_team"),
                             ("agent_id", "unknown_agent"), ("task_id", "unknown_task")):
            with self.subTest(field=field):
                with self.assertRaises(ValueError):
                    self.start(**{field: value})
                with self.assertRaises(ValueError):
                    record_result(self.start(), self.result(**{field: value}))

    def test_duplicate_execution_id_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate run_id"):
            self.start(self.start(), self.manifest["tasks"][1])

    def test_timestamps_and_execution_provenance_required(self):
        for started_at in ("2026-09-10T12:01:00", "invalid", "2026-09-09T12:00:00Z"):
            with self.subTest(started_at=started_at), self.assertRaises(ValueError):
                self.start(started_at=started_at)
        for override in (
            {"finished_at": CREATED}, {"run_id": "another-run"}, {"backend": "another-backend"},
            {"started_at": CREATED}, {"provenance": None}, {"provenance": {}},
            {"output": ""}, {"output_sha256": "wrong"}, {"status": "queued"},
        ):
            with self.subTest(override=override), self.assertRaises(ValueError):
                record_result(self.start(), self.result(**override))
        for field in ("execution_reference", "code_revision", "sources"):
            result = self.result()
            del result["provenance"][field]
            with self.subTest(missing=field), self.assertRaises(ValueError):
                record_result(self.start(), result)

    def test_failure_retains_error_and_partial_output(self):
        result = self.result(status="failed", error="External executor timed out.", output="Partial notes.")
        result["provenance"]["sources"] = []
        failed = record_result(self.start(), result)
        self.assertEqual(execution_summary(failed)["failed_task_count"], 1)
        self.assertEqual(execution_summary(failed)["completed_task_count"], 0)
        self.assertEqual(failed["tasks"][0]["error"], "External executor timed out.")
        self.assertEqual(failed["tasks"][0]["output"], "Partial notes.")
        with self.assertRaises(ValueError):
            record_result(self.start(), self.result(status="failed", error=""))
        with self.assertRaises(ValueError):
            record_result(self.start(), self.result(error="Cannot claim success with an error"))

    def test_failed_batch_does_not_partially_modify_input(self):
        running = self.start()
        before = deepcopy(running)
        with self.assertRaises(ValueError):
            record_results(running, [self.result(), self.result(task_id="unknown")])
        self.assertEqual(running, before)


if __name__ == "__main__":
    unittest.main()
