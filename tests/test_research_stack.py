import unittest

from src.council.quality import DIMENSIONS, assess_quality
from src.council.benchmark import BenchmarkCaseResult, benchmark_summary
from src.council.physics_verifier import PhysicsCheck
from src.council.reproducibility import RunManifest, reproducibility_check
from src.council.calibration import CalibrationPoint, calibration_report


class ResearchStackTests(unittest.TestCase):
    def test_quality_research99_candidate(self):
        scores = {name: 5.0 for name in DIMENSIONS}
        result = assess_quality(scores)
        self.assertTrue(result.research_99_candidate)
        self.assertEqual(result.normalized_score, 100.0)

    def test_reproducibility_manifest(self):
        manifest = RunManifest(
            question="test",
            code_revision="abc123",
            model_or_solver="solver-v1",
            parameters={"x": 1},
            data_sources=["source-a"],
            random_seed=42,
        )
        report = reproducibility_check(manifest)
        self.assertTrue(report["reproducible_manifest"])
        self.assertEqual(len(report["fingerprint"]), 64)

    def test_physics_gate(self):
        check = PhysicsCheck(True, True, True, True, True, True)
        self.assertTrue(check.passed)

    def test_calibration(self):
        points = [
            CalibrationPoint(0.95, True),
            CalibrationPoint(0.85, True),
            CalibrationPoint(0.15, False),
            CalibrationPoint(0.05, False),
        ]
        self.assertTrue(calibration_report(points)["passed"])

    def test_benchmark_fail_closed(self):
        quality = assess_quality({name: 5.0 for name in DIMENSIONS})
        case = BenchmarkCaseResult(
            case_id="c1",
            quality=quality,
            evidence_complete=True,
            reproducible=True,
            physics_gate_passed=True,
            red_team_passed=True,
            calibration_passed=False,
            external_or_blinded=True,
        )
        summary = benchmark_summary([case])
        self.assertFalse(summary["research_99_certified"])


if __name__ == "__main__":
    unittest.main()
