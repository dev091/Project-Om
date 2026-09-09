import unittest

from src.brahma.core import BrahmaEngine
from src.brahma.decomposition import LEVELS, graph_levels
from src.brahma.schemas import BrahmaResearchRequest, EvidenceState


class BrahmaPhase1Tests(unittest.TestCase):
    def setUp(self):
        self.request = BrahmaResearchRequest(
            intent="Research a safe target",
            target_name="water",
            required_properties={"phase": "liquid"},
        )

    def test_multiscale_contract_is_complete(self):
        blueprint = BrahmaEngine(code_revision="test-rev").plan(self.request)
        self.assertEqual(graph_levels(blueprint.decomposition_graph), list(LEVELS))

    def test_unknown_science_fails_closed(self):
        blueprint = BrahmaEngine(code_revision="test-rev").plan(self.request)
        self.assertEqual(blueprint.evidence_state, EvidenceState.SPECULATIVE)
        self.assertEqual(blueprint.pathways, [])
        self.assertTrue(blueprint.missing_knowledge)

    def test_provenance_is_stable(self):
        engine = BrahmaEngine(code_revision="abc123")
        a = engine.plan(self.request)
        b = engine.plan(self.request)
        self.assertEqual(a.provenance_fingerprint, b.provenance_fingerprint)
        self.assertEqual(len(a.provenance_fingerprint), 64)

    def test_safe_scope_assumption_is_explicit(self):
        blueprint = BrahmaEngine(code_revision="test-rev").plan(self.request)
        self.assertTrue(any(a.critical for a in blueprint.assumptions))


if __name__ == "__main__":
    unittest.main()
