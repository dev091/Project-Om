import json
import math
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest

from src.council.self_improvement import (
    Candidate, ImprovementPolicy, NumericalCase, canonical, digest, run_cycle, verify_report,
)
from src.council.improvement_ledger import EMPTY_LEDGER_HEAD, record_cycle, read_ledger, used_validation_digests
from src.council.quality import DIMENSIONS, assess_quality


def candidate(name, callback):
    return Candidate(name, digest({"test_fixture": name}), callback)


def dev_cases():
    return [NumericalCase(f"d{i}", (float(i),), float(i)) for i in range(5)]


def val_cases():
    return [NumericalCase(f"v{i}", (float(i),), float(i)) for i in range(10, 40)]


def measured_cycle(**overrides):
    values = dict(baseline=candidate("base", lambda x: x + 1),
                  candidates=[candidate("better", lambda x: x + 0.5)],
                  development=dev_cases(), validation=val_cases(), source_revision="test-fixture",
                  previously_used_validation_digests=())
    values.update(overrides)
    return run_cycle(**values)


class SelfImprovementTests(unittest.TestCase):
    def test_public_identity_fields_cannot_authenticate_revision(self):
        forged = Candidate(
            "forged", "0" * 64, lambda x: x,
            authority_id="caller", repository_revision="a" * 40,
            identity_sha256="1" * 64, source_path="caller.py",
            callable_qualname="predict", config_sha256="2" * 64,
            dependencies_sha256="3" * 64,
        )
        report = measured_cycle(
            baseline=forged,
            candidates=[replace(forged, version="forged-2", predict=lambda x: x)],
            source_revision="a" * 40,
        )
        self.assertFalse(report["source_revision_authenticated"])

    def test_actual_callbacks_are_executed_and_counted(self):
        calls = []
        result = measured_cycle(candidates=[candidate("better", lambda x: calls.append(x) or x + 0.5)])
        self.assertEqual(len(calls), 70)
        self.assertEqual(result["prediction_calls"], 140)
        self.assertEqual(result["decision"], "development_candidate_only")
        self.assertAlmostEqual(result["relative_error_reduction"], 0.5)
        self.assertEqual(result["validation_wins"], 30)
        self.assertEqual(result["independent_model_runs"], 0)
        self.assertFalse(result["production_promotion_performed"])
        self.assertFalse(result["scientific_capability_certified"])

    def test_no_forced_one_percent_gain(self):
        r = measured_cycle(candidates=[candidate("same", lambda x: x + 1)])
        self.assertEqual(r["decision"], "hold_baseline")
        self.assertEqual(r["recommended_version"], "base")

    def test_regression_is_rejected(self):
        r = measured_cycle(candidates=[candidate("worse", lambda x: x + 2)])
        self.assertEqual(r["decision"], "hold_baseline")
        self.assertEqual(r["validation_regressions"], 30)

    def test_single_case_regression_blocks_mean_improvement(self):
        r = measured_cycle(candidates=[candidate("one_bad_case", lambda x: x + (2 if x == 10 else 0))])
        self.assertGreater(r["relative_error_reduction"], 0)
        self.assertEqual(r["validation_regressions"], 1)
        self.assertEqual(r["decision"], "hold_baseline")

    def test_tiny_gain_below_target_rejected(self):
        r = measured_cycle(candidates=[candidate("tiny", lambda x: x + .999)])
        self.assertEqual(r["decision"], "hold_baseline")

    def test_exact_baseline_no_division_by_zero(self):
        r = measured_cycle(baseline=candidate("exact", lambda x: x))
        self.assertIsNone(r["relative_error_reduction"])
        self.assertEqual(r["decision"], "hold_baseline")

    def test_empty_and_duplicate_cases_rejected(self):
        for value in [[], [dev_cases()[0], dev_cases()[0]]]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                measured_cycle(development=value)

    def test_duplicate_inputs_not_hidden_by_different_ids(self):
        c = dev_cases()[0]
        with self.assertRaises(ValueError):
            measured_cycle(development=[c, replace(c, case_id="new-id")])

    def test_id_leakage_rejected(self):
        vals = val_cases()
        vals[0] = replace(vals[0], case_id="d0")
        with self.assertRaises(ValueError): measured_cycle(validation=vals)

    def test_input_leakage_rejected(self):
        vals = val_cases()
        vals[0] = replace(vals[0], inputs=(0.0,))
        with self.assertRaises(ValueError): measured_cycle(validation=vals)

    def test_minimum_case_count(self):
        with self.assertRaises(ValueError): measured_cycle(validation=val_cases()[:2])

    def test_candidate_budget(self):
        with self.assertRaises(ValueError):
            measured_cycle(candidates=[candidate(str(i), lambda x: x) for i in range(5)])

    def test_duplicate_candidate_version(self):
        with self.assertRaises(ValueError): measured_cycle(candidates=[candidate("base", lambda x: x)])

    def test_no_candidates(self):
        with self.assertRaises(ValueError): measured_cycle(candidates=[])

    def test_call_budget_enforced_before_any_callback(self):
        calls = []
        with self.assertRaises(ValueError):
            measured_cycle(baseline=candidate("base", lambda x: calls.append(x) or x),
                           policy=ImprovementPolicy(maximum_evaluations=1))
        self.assertEqual(calls, [])

    def test_callback_exception_preserved_not_silently_dropped(self):
        def broken(x): raise RuntimeError("test failure")
        r = measured_cycle(candidates=[candidate("broken", broken)])
        self.assertEqual(r["decision"], "hold_baseline")
        self.assertFalse(r["validation_consumed"])
        self.assertTrue(r["candidate_development"][0]["errors"])

    def test_invalid_baseline_cannot_nominate(self):
        r = measured_cycle(baseline=candidate("base", lambda x: float("nan")))
        self.assertEqual(r["decision"], "hold_baseline")

    def test_invalid_predictions(self):
        for bad in [True, "1", None, float("nan"), float("inf"), -float("inf")]:
            with self.subTest(bad=bad):
                r = measured_cycle(candidates=[candidate("bad", lambda x: bad)])
                self.assertEqual(r["decision"], "hold_baseline")

    def test_nondeterministic_replay_is_rejected(self):
        counter = [0]
        def nondeterministic(x):
            counter[0] += 1
            return x + counter[0] / 1000
        r = measured_cycle(candidates=[candidate("unstable", nondeterministic)])
        self.assertFalse(r["candidate_development"][0]["valid"])

    def test_validation_failure_does_not_fall_back_to_other_candidates(self):
        r = measured_cycle(candidates=[candidate("overfit", lambda x: x if x < 10 else float("nan")),
                                      candidate("other", lambda x: x + .5)])
        self.assertEqual(r["candidate_validation"]["version"], "overfit")
        self.assertEqual(r["decision"], "hold_baseline")
        self.assertIsNone(r["candidate_validation"]["mean_normalized_absolute_error"])

    def test_sign_test_not_replaced_by_average_score(self):
        r = measured_cycle(candidates=[candidate("sparse", lambda x: x if x == 10 else x + 1)])
        self.assertGreater(r["relative_error_reduction"], .01)
        self.assertEqual(r["sign_test_p_value"], .5)
        self.assertEqual(r["decision"], "hold_baseline")

    def test_fresh_validation_required_including_reordered_data(self):
        r = measured_cycle()
        for vals in [val_cases(), list(reversed(val_cases())),
                     [replace(c, case_id="renamed-" + c.case_id) for c in val_cases()]]:
            with self.subTest(order=vals[0].case_id), self.assertRaises(ValueError):
                measured_cycle(validation=vals, previously_used_validation_digests=[r["validation_digest"]])

    def test_validation_history_argument_is_mandatory(self):
        with self.assertRaises(TypeError):
            run_cycle(candidate("base", lambda x: x + 1),
                      [candidate("better", lambda x: x)], dev_cases(), val_cases(),
                      source_revision="caller-only")

    def test_run_and_authority_identity_are_paired_and_fail_closed(self):
        with self.assertRaises(ValueError):
            measured_cycle(run_id='run-only')
        with self.assertRaises(ValueError):
            measured_cycle(repository_authority={})
        with self.assertRaises(ValueError):
            measured_cycle(run_id='forged', repository_authority={
                'authority_id': 'forged', 'source_revision': 'test-fixture',
                'manifest_path': 'authority.json', 'manifest_git_blob_sha': 'a' * 40,
                'manifest_sha256': 'b' * 64, 'policy_sha256': 'c' * 64,
            })

    def test_report_checksum_detects_mutation(self):
        r = measured_cycle()
        self.assertTrue(verify_report(r))
        r["decision"] = "invented_success"
        self.assertFalse(verify_report(r))

    def test_repeat_fixture_matches_exactly(self):
        self.assertEqual(measured_cycle(), measured_cycle())

    def test_nonfinite_data_and_mutable_inputs_rejected(self):
        for value in [float("nan"), float("inf"), True, "4"]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                NumericalCase("bad", (1.0,), value)
        with self.assertRaises(ValueError): NumericalCase("bad", [1], 1)

    def test_policy_validation(self):
        for kwargs in [dict(repetitions=1), dict(repetitions=True), dict(maximum_candidates=0),
                       dict(significance_level=1), dict(significance_level=float("nan")),
                       dict(target_relative_error_reduction=0), dict(replay_tolerance=-1),
                       dict(replay_tolerance=1e-11)]:
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError): ImprovementPolicy(**kwargs)
        with self.assertRaises(TypeError): ImprovementPolicy.from_mapping({"silent_typo": 3})

    def test_source_digest_format_and_callback_required(self):
        with self.assertRaises(ValueError): Candidate("x", "not-a-hash", lambda x: x)
        with self.assertRaises(ValueError): Candidate("x", digest("x"), None)


class LearningLedgerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "ledger.jsonl"
        self.head = EMPTY_LEDGER_HEAD

    def record(self, report, lessons):
        self.head = record_cycle(self.path, report, lessons, expected_head=self.head)
        return self.head

    def test_archive_and_recover_learning(self):
        r = measured_cycle()
        head = self.record(r, ["test lesson"])
        rows = read_ledger(self.path, head)
        self.assertEqual(rows[0]["lessons"], ["test lesson"])
        self.assertEqual(used_validation_digests(self.path, expected_head=head), (r["validation_digest"],))
        self.assertIn('run_id', rows[0]['payload'])

    def test_negative_results_are_kept(self):
        r = measured_cycle(candidates=[candidate("worse", lambda x: x + 2)])
        self.record(r, ["rejected regression"])
        self.assertEqual(read_ledger(self.path)[0]["payload"]["decision"], "hold_baseline")

    def test_duplicate_report_rejected(self):
        r = measured_cycle(); self.record(r, ["lesson"])
        with self.assertRaises(ValueError):
            record_cycle(self.path, r, ["duplicate"], expected_head=self.head)

    def test_new_report_cannot_reuse_same_validation(self):
        self.record(measured_cycle(), ["lesson"])
        r = measured_cycle(candidates=[candidate("new-candidate", lambda x: x)])
        with self.assertRaises(ValueError):
            record_cycle(self.path, r, ["reuse"], expected_head=self.head)

    def test_corrupt_report_rejected(self):
        r = measured_cycle(); r["decision"] = "promote"
        with self.assertRaises(ValueError):
            record_cycle(self.path, r, ["lesson"], expected_head=self.head)

    def test_tamper_detected(self):
        self.record(measured_cycle(), ["lesson"])
        data = self.path.read_text().replace('"lesson"', '"tampered"')
        self.path.write_text(data)
        with self.assertRaises(ValueError): read_ledger(self.path)

    def test_truncation_detected_against_stored_head(self):
        head = self.record(measured_cycle(), ["lesson"])
        self.path.write_text("")
        with self.assertRaises(ValueError): read_ledger(self.path, head)

    def test_concurrent_writer_lock(self):
        lock = self.path.with_name(self.path.name + ".lock"); lock.touch()
        with self.assertRaises(FileExistsError):
            record_cycle(self.path, measured_cycle(), ["lesson"], expected_head=self.head)
        self.assertTrue(lock.exists())

    def test_empty_lesson_rejected(self):
        with self.assertRaises(ValueError):
            record_cycle(self.path, measured_cycle(), [], expected_head=self.head)

    def test_blank_record_rejected(self):
        self.path.write_text("\n")
        with self.assertRaises(ValueError): read_ledger(self.path)

    def test_missing_or_wrong_expected_head_fails_closed(self):
        with self.assertRaises(TypeError):
            used_validation_digests(self.path)
        with self.assertRaises(ValueError):
            used_validation_digests(self.path, expected_head="f" * 64)
        self.record(measured_cycle(), ["lesson"])
        with self.assertRaises(ValueError):
            record_cycle(self.path, measured_cycle(candidates=[candidate("fresh", lambda x: x)]),
                         ["wrong head"], expected_head=EMPTY_LEDGER_HEAD)


class QualityRegressionTests(unittest.TestCase):
    def test_nonfinite_and_coerced_values_rejected(self):
        for value in [float("nan"), float("inf"), -float("inf"), True, "5", None, 10**1000]:
            scores = {k: 5.0 for k in DIMENSIONS}; scores[DIMENSIONS[0]] = value
            with self.subTest(value_type=type(value).__name__), self.assertRaises(ValueError): assess_quality(scores)

    def test_rounding_cannot_upgrade_below_threshold(self):
        result = assess_quality({k: 4.9499 for k in DIMENSIONS})
        self.assertEqual(result.normalized_score, 99.0)
        self.assertFalse(result.research_99_candidate)
        self.assertEqual(result.band, "exceptional_internal")

    def test_existing_perfect_case_remains_supported(self):
        self.assertTrue(assess_quality({k: 5.0 for k in DIMENSIONS}).research_99_candidate)

    def test_critical_defect_blocks_candidate(self):
        self.assertFalse(assess_quality({k: 5.0 for k in DIMENSIONS}, ["failed evidence"]).research_99_candidate)

    def test_missing_dimension_rejected(self):
        with self.assertRaises(ValueError): assess_quality({})

    def test_negative_and_too_high_scores_rejected(self):
        for value in [-1.0, 6.0]:
            with self.subTest(value=value), self.assertRaises(ValueError): assess_quality({k: value for k in DIMENSIONS})


if __name__ == "__main__":
    unittest.main()
