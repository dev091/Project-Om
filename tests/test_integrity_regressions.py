"""Regressions for observed routing and evidence-integrity failures."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.brahma.core import BrahmaEngine
from src.brahma.schemas import BrahmaResearchRequest, EvidenceState
from src.council.executor import AgentResult
from src.council.quorum import evaluate_quorum
from src.council.registry import CouncilRegistry
from src.council.reproducibility import RunManifest, reproducibility_check
from src.council.router import CouncilRouter


class IntegrityRegressions(unittest.TestCase):
    def test_water_routes_to_relevant_science_and_required_reviews(self):
        router = CouncilRouter(CouncilRegistry())
        for question in ("water", "H2O"):
            with self.subTest(question=question):
                selected = set(router.route(question))
                self.assertTrue({
                    "chemistry_molecular", "thermo_energy_statistical",
                    "metrology_verification", "safety_ethics_governance",
                }.issubset(selected))

    def test_unknown_target_receives_full_council_intake(self):
        registry = CouncilRegistry()
        selected = CouncilRouter(registry).route("xyzzy")
        self.assertEqual(set(selected), {team["id"] for team in registry.teams})
        self.assertEqual(len(selected), len(set(selected)))

    @staticmethod
    def result(agent_id, team="chemistry_molecular", role="theorist"):
        return AgentResult(agent_id, team, role, "test fixture", 0.5, [], [], [])

    def test_duplicate_rows_cannot_impersonate_independent_quorum(self):
        first = self.result("same")
        review = self.result("same", "metrology_verification", "skeptic_red_team")
        report = evaluate_quorum([first, first, review])
        self.assertFalse(report["passed"])
        self.assertEqual(report["unique_agent_count"], 1)
        self.assertEqual(report["duplicate_agent_ids"], ["same"])

    def test_blank_identity_cannot_complete_quorum(self):
        report = evaluate_quorum([
            self.result("researcher"), self.result("reviewer"),
            self.result(" ", "metrology_verification", "skeptic_red_team"),
        ])
        self.assertFalse(report["passed"])

    def test_distinct_specialists_can_complete_metadata_quorum(self):
        report = evaluate_quorum([
            self.result("researcher"), self.result("reviewer"),
            self.result("skeptic", "metrology_verification", "skeptic_red_team"),
        ])
        self.assertTrue(report["passed"])
        self.assertEqual(report["unique_agent_count"], 3)

    def test_target_intent_does_not_establish_scientific_evidence(self):
        for target in ("water", "perpetual motion matter generator"):
            with self.subTest(target=target):
                blueprint = BrahmaEngine().plan(BrahmaResearchRequest("research", target))
                self.assertEqual(blueprint.decomposition_graph[0].evidence_state, EvidenceState.SPECULATIVE)
                self.assertEqual(blueprint.evidence_state, EvidenceState.SPECULATIVE)

    def test_placeholder_manifest_cannot_claim_ready_metadata(self):
        report = reproducibility_check(RunManifest("test", "unknown", "none", {}, ["placeholder"]))
        self.assertFalse(report["reproducible_manifest"])
        self.assertEqual(set(report["missing"]), {"code_revision", "model_or_solver", "data_sources"})

    def test_any_blank_or_placeholder_source_blocks_metadata_readiness(self):
        for source in ("", " ", "TBD", "unknown"):
            with self.subTest(source=source):
                report = reproducibility_check(RunManifest("test", "abc123", "solver-v1", {}, ["source-a", source]))
                self.assertFalse(report["reproducible_manifest"])

    def test_complete_manifest_is_metadata_validation_only(self):
        report = reproducibility_check(RunManifest("test", "abc123", "solver-v1", {}, ["source-a"]))
        self.assertTrue(report["reproducible_manifest"])
        self.assertEqual(report["validation_scope"], "metadata_only")


class TestFileStructureRegressions(unittest.TestCase):
    """No test class may be defined after its file's `__main__` block.

    `tests/test_resource_accounting.py` had `ReviewFindingRegressionTests`
    defined below `if __name__ == "__main__": unittest.main()`. Under
    `unittest discover` -- what CI runs -- all 67 tests collected and passed.
    Running the file directly collected 62 and silently omitted the five
    regression tests for the Safety review findings, because `unittest.main()`
    had already executed against the module as it stood at that line.

    A green run that quietly drops its regression tests is worse than a red
    one, so this pins the file layout rather than trusting the convention.
    """

    @staticmethod
    def _classes_after_main(path):
        """Names of classes defined below the file's `__main__` guard."""
        lines = path.read_text(encoding="utf-8").splitlines()
        for index, line in enumerate(lines):
            if line.startswith('if __name__ == "__main__":'):
                return [
                    stripped.split()[1].split("(")[0]
                    for stripped in lines[index + 1:]
                    if stripped.startswith("class ")
                ]
        return []

    def test_no_test_file_defines_a_class_after_its_main_block(self):
        offenders = {}
        for path in sorted(Path(__file__).parent.glob("test_*.py")):
            stranded = self._classes_after_main(path)
            if stranded:
                offenders[path.name] = stranded
        self.assertEqual(
            offenders,
            {},
            "these classes are never collected when the file is run "
            f"directly: {offenders}",
        )

    def test_the_guard_detects_a_stranded_class(self):
        """The check must fail when a file really is malformed."""
        with TemporaryDirectory() as tmp:
            bad = Path(tmp) / "test_bad.py"
            bad.write_text(
                'if __name__ == "__main__":\n'
                "    unittest.main()\n\n\n"
                "class StrandedTests(unittest.TestCase):\n"
                "    pass\n",
                encoding="utf-8",
            )
            self.assertEqual(self._classes_after_main(bad), ["StrandedTests"])


if __name__ == "__main__":
    unittest.main()
