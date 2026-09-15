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
CODE_REVISION = "9a6265a503dcaf2e56298927355859e9e8aa6b9c"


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
                "execution_reference": "test-fixture://run-1", "code_revision": CODE_REVISION,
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
        self.assertEqual(self.manifest["schema_version"], "1.1")
        self.assertEqual(self.manifest["manifest_revision"], 0)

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
        running = self.start(expected_revision=0)
        self.assertEqual(self.task["status"], "queued")
        self.assertEqual(self.manifest["manifest_revision"], 0)
        self.assertEqual(running["manifest_revision"], 1)
        self.assertEqual(execution_summary(running)["running_task_count"], 1)
        completed = record_result(running, self.result(), expected_revision=1)
        self.assertEqual(running["tasks"][0]["status"], "running")
        self.assertEqual(running["manifest_revision"], 1)
        self.assertEqual(completed["manifest_revision"], 2)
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

    def test_stale_snapshot_revision_conflicts(self):
        running = self.start(expected_revision=0)
        with self.assertRaisesRegex(ValueError, "revision conflict"):
            self.start(running, expected_revision=0, run_id="stale-run")
        completed = record_result(running, self.result(), expected_revision=1)
        with self.assertRaisesRegex(ValueError, "revision conflict"):
            record_result(completed, self.result(), expected_revision=1)
        self.assertEqual(completed["manifest_revision"], 2)

    def test_legacy_manifest_and_callers_migrate_on_update(self):
        legacy = deepcopy(self.manifest)
        legacy["schema_version"] = "1.0"
        del legacy["manifest_revision"]
        running = self.start(legacy)
        self.assertNotIn("manifest_revision", legacy)
        self.assertEqual(running["schema_version"], "1.1")
        self.assertEqual(running["manifest_revision"], 1)
        completed = record_result(running, self.result())
        self.assertEqual(completed["manifest_revision"], 2)

    def test_invalid_revision_contract_rejected(self):
        running = self.start(expected_revision=0)
        for expected in (-1, True, "1"):
            with self.subTest(expected=expected), self.assertRaises(ValueError):
                record_result(running, self.result(), expected_revision=expected)
        invalid = deepcopy(running)
        invalid["manifest_revision"] = -1
        with self.assertRaisesRegex(ValueError, "manifest_revision"):
            record_result(invalid, self.result())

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

    def test_placeholder_and_invalid_completed_provenance_rejected(self):
        running = self.start()
        for revision in (
            "unknown", "placeholder", "a" * 39, "a" * 41, "A" * 40,
            "g" * 40, "fixture-revision",
        ):
            result = self.result()
            result["provenance"]["code_revision"] = revision
            with self.subTest(code_revision=revision), self.assertRaises(ValueError):
                record_result(running, result)
        for source in ("placeholder", "UNKNOWN", "tbd: citation"):
            result = self.result()
            result["provenance"]["sources"] = [source]
            with self.subTest(source=source), self.assertRaisesRegex(ValueError, "placeholder"):
                record_result(running, result)
        with self.assertRaisesRegex(ValueError, "placeholder"):
            self.start(execution_reference="placeholder")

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

    def test_successful_batch_is_atomic_single_revision(self):
        first_running = self.start(expected_revision=0)
        second_task = self.manifest["tasks"][1]
        running = self.start(
            first_running, second_task, expected_revision=1, run_id="test-run-2",
            execution_reference="test-fixture://run-2",
        )
        second_result = self.result(
            **{key: second_task[key] for key in ("task_id", "agent_id", "team_id", "role")},
            run_id="test-run-2", execution_reference="test-fixture://run-2",
        )
        second_result["provenance"]["execution_reference"] = "test-fixture://run-2"
        completed = record_results(
            running, [self.result(), second_result], expected_revision=2,
        )
        self.assertEqual(running["manifest_revision"], 2)
        self.assertEqual(completed["manifest_revision"], 3)
        self.assertEqual(execution_summary(completed)["completed_task_count"], 2)


if __name__ == "__main__":
    unittest.main()
