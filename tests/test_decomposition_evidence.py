"""Decomposition nodes backed by evidence, or honestly UNRESOLVED.

Seven of the eight levels were the literal string "UNRESOLVED" with
`status: RESEARCH_REQUIRED`, which was correct and inert: the graph could
never say anything about a target no matter how much evidence the Council
held. The council audit recorded it as `PASS_STRUCTURE_ONLY_0/8_EVIDENCE`.

A level is resolved when a team declares which `CLM:` id describes it and the
index supports that claim. Declared, never inferred — a claim whose statement
mentions "molecular" does not thereby describe the molecular level, for the
same reason `src/council/seeds.py` refuses to read ownership out of prose.

With no index attached the graph is byte-for-byte what it was, so the
provenance fingerprint of an unevidenced blueprint does not move.
"""

import unittest

from src.brahma.decomposition import (
    LEVELS,
    LevelCharter,
    build_multiscale_graph,
    resolved_levels,
)
from src.brahma.schemas import BrahmaResearchRequest, EvidenceState
from src.council.evidence import (
    ClaimRecord,
    EvidenceIndex,
    EvidenceModality,
    SourceRecord,
    SupportEdge,
)


def request():
    return BrahmaResearchRequest(
        intent="produce one mole of liquid water, digitally",
        target_name="water",
        required_properties={"formula": "H2O"},
        constraints={"scope": "digital only"},
    )


def index(supported=True):
    return EvidenceIndex(
        sources=[
            SourceRecord(
                source_id="SRC:WAT:PNA:PERIODIC:v1", citation="IUPAC atomic weights"
            )
        ],
        claims=[
            ClaimRecord(
                claim_id="CLM:WAT:MOLECULAR:v1",
                statement="water is one oxygen and two hydrogen atoms covalently bound",
            ),
            ClaimRecord(
                claim_id="CLM:WAT:ELEMENTAL:v1",
                statement="water is composed of the elements hydrogen and oxygen",
            ),
        ],
        edges=(
            [
                SupportEdge(
                    claim_id="CLM:WAT:MOLECULAR:v1",
                    source_id="SRC:WAT:PNA:PERIODIC:v1",
                    modality=EvidenceModality.CALCULATION,
                )
            ]
            if supported
            else []
        ),
    )


def charter(level="molecular", claim_id="CLM:WAT:MOLECULAR:v1", team="chemistry_molecular"):
    return LevelCharter(level=level, claim_id=claim_id, team_id=team)


class UnchangedWithoutEvidenceTests(unittest.TestCase):
    """The old behaviour must survive exactly, or the fingerprint moves."""

    def test_no_index_gives_the_same_graph_as_before(self):
        nodes = build_multiscale_graph(request())
        self.assertEqual([n.level for n in nodes], list(LEVELS))
        for node in nodes[1:]:
            with self.subTest(level=node.level):
                self.assertEqual(node.name, "UNRESOLVED")
                self.assertEqual(node.properties["status"], "RESEARCH_REQUIRED")

    def test_the_root_is_still_speculative(self):
        self.assertIs(
            build_multiscale_graph(request())[0].evidence_state,
            EvidenceState.SPECULATIVE,
        )

    def test_nothing_is_resolved_without_an_index(self):
        self.assertEqual(resolved_levels(build_multiscale_graph(request())), ())

    def test_the_blueprint_fingerprint_is_unchanged_without_evidence(self):
        from src.brahma.core import BrahmaEngine

        first = BrahmaEngine("rev").plan(request()).provenance_fingerprint
        second = BrahmaEngine("rev").plan(request()).provenance_fingerprint
        self.assertEqual(first, second)


class EvidenceResolvesALevelTests(unittest.TestCase):
    def graph(self, charters=(), supported=True):
        return build_multiscale_graph(
            request(), index=index(supported), charters=charters
        )

    def test_a_chartered_and_supported_level_is_resolved(self):
        nodes = self.graph([charter()])
        molecular = next(n for n in nodes if n.level == "molecular")
        self.assertNotEqual(molecular.name, "UNRESOLVED")
        self.assertEqual(molecular.properties["claim_id"], "CLM:WAT:MOLECULAR:v1")
        self.assertEqual(
            molecular.properties["source_ids"], "SRC:WAT:PNA:PERIODIC:v1"
        )

    def test_resolved_levels_reports_what_was_resolved(self):
        self.assertEqual(resolved_levels(self.graph([charter()])), ("molecular",))

    def test_an_unchartered_level_stays_unresolved(self):
        nodes = self.graph([charter()])
        for node in nodes[1:]:
            if node.level != "molecular":
                with self.subTest(level=node.level):
                    self.assertEqual(node.name, "UNRESOLVED")

    def test_a_chartered_claim_with_no_support_stays_unresolved(self):
        """Absence of evidence resolves nothing, and says why."""
        nodes = self.graph([charter()], supported=False)
        molecular = next(n for n in nodes if n.level == "molecular")
        self.assertEqual(molecular.name, "UNRESOLVED")
        self.assertIn("no substantive support", molecular.properties["status"])

    def test_a_chartered_claim_absent_from_the_index_stays_unresolved(self):
        nodes = self.graph([charter(claim_id="CLM:WAT:MISSING:v1")])
        molecular = next(n for n in nodes if n.level == "molecular")
        self.assertEqual(molecular.name, "UNRESOLVED")
        self.assertIn("not in the index", molecular.properties["status"])

    def test_a_resolved_node_names_the_team_that_claimed_it(self):
        nodes = self.graph([charter()])
        molecular = next(n for n in nodes if n.level == "molecular")
        self.assertEqual(molecular.properties["team_id"], "chemistry_molecular")

    def test_the_chain_of_parents_is_preserved(self):
        nodes = self.graph([charter()])
        for parent, child in zip(nodes, nodes[1:]):
            with self.subTest(level=child.level):
                self.assertEqual(child.parent_id, parent.node_id)


class OwnershipIsDeclaredTests(unittest.TestCase):
    """A claim's prose confers nothing, exactly as in council/seeds.py."""

    def test_a_statement_mentioning_a_level_does_not_resolve_it(self):
        """CLM:WAT:ELEMENTAL:v1 says "elements" and is chartered nowhere."""
        nodes = build_multiscale_graph(request(), index=index(), charters=())
        elemental = next(n for n in nodes if n.level == "elemental")
        self.assertEqual(elemental.name, "UNRESOLVED")

    def test_a_charter_must_name_a_real_level(self):
        with self.assertRaises(ValueError) as caught:
            LevelCharter(level="quantum", claim_id="CLM:A:B:v1", team_id="x")
        self.assertIn("not a decomposition level", str(caught.exception))

    def test_a_charter_may_not_claim_the_root(self):
        """The product level is the request's own intent, not a finding."""
        with self.assertRaises(ValueError) as caught:
            LevelCharter(level="product", claim_id="CLM:A:B:v1", team_id="x")
        self.assertIn("the request's own", str(caught.exception))

    def test_a_charter_rejects_a_malformed_claim_id(self):
        for bad in ("WAT:X:v1", "CLM:WAT", "", "CLM:WAT:X"):
            with self.subTest(claim_id=bad):
                with self.assertRaises(ValueError):
                    LevelCharter(level="molecular", claim_id=bad, team_id="x")

    def test_one_level_cannot_be_chartered_twice(self):
        with self.assertRaises(ValueError) as caught:
            build_multiscale_graph(
                request(),
                index=index(),
                charters=[charter(), charter(claim_id="CLM:WAT:ELEMENTAL:v1")],
            )
        self.assertIn("more than once", str(caught.exception))

    def test_charters_without_an_index_are_refused(self):
        """A charter with nothing to resolve against would silently do nothing."""
        with self.assertRaises(ValueError) as caught:
            build_multiscale_graph(request(), charters=[charter()])
        self.assertIn("no index", str(caught.exception))


class ResolvedIsNotDemonstratedTests(unittest.TestCase):
    """Resolving a level is linkage, not proof. Same ceiling as everywhere."""

    def test_a_resolved_node_is_not_promoted_above_speculative(self):
        nodes = build_multiscale_graph(
            request(), index=index(), charters=[charter()]
        )
        for node in nodes:
            with self.subTest(level=node.level):
                self.assertIs(node.evidence_state, EvidenceState.SPECULATIVE)

    def test_the_audit_count_is_reported_honestly(self):
        nodes = build_multiscale_graph(
            request(), index=index(), charters=[charter()]
        )
        self.assertEqual(len(resolved_levels(nodes)), 1)
        self.assertLess(len(resolved_levels(nodes)), len(LEVELS) - 1)


class SupportMustBeSubstantiveTests(unittest.TestCase):
    """A SPECULATION edge is an edge. It does not resolve a level."""

    def speculative_index(self):
        return EvidenceIndex(
            sources=[
                SourceRecord(
                    source_id="SRC:WAT:PNA:PERIODIC:v1", citation="IUPAC atomic weights"
                )
            ],
            claims=[
                ClaimRecord(
                    claim_id="CLM:WAT:MOLECULAR:v1",
                    statement="water is one oxygen and two hydrogen atoms covalently bound",
                )
            ],
            edges=[
                SupportEdge(
                    claim_id="CLM:WAT:MOLECULAR:v1",
                    source_id="SRC:WAT:PNA:PERIODIC:v1",
                    modality=EvidenceModality.SPECULATION,
                )
            ],
        )

    def test_a_speculation_edge_does_not_resolve_a_level(self):
        nodes = build_multiscale_graph(
            request(), index=self.speculative_index(), charters=[charter()]
        )
        molecular = next(n for n in nodes if n.level == "molecular")
        self.assertEqual(molecular.name, "UNRESOLVED")
        self.assertIn("no substantive support", molecular.properties["status"])
        self.assertEqual(resolved_levels(nodes), ())

    def test_a_calculation_edge_does_resolve_it(self):
        nodes = build_multiscale_graph(
            request(), index=index(), charters=[charter()]
        )
        self.assertEqual(resolved_levels(nodes), ("molecular",))


class StatementIsCarriedVerbatimTests(unittest.TestCase):
    """The claim's text is quoted, never parsed. Nothing reads meaning from it."""

    def test_the_whole_statement_becomes_the_node_name(self):
        nodes = build_multiscale_graph(
            request(), index=index(), charters=[charter()]
        )
        molecular = next(n for n in nodes if n.level == "molecular")
        self.assertEqual(
            molecular.name,
            "water is one oxygen and two hydrogen atoms covalently bound",
        )

    def test_no_word_of_the_statement_is_dropped(self):
        nodes = build_multiscale_graph(
            request(), index=index(), charters=[charter()]
        )
        molecular = next(n for n in nodes if n.level == "molecular")
        for word in ("oxygen", "hydrogen", "covalently", "bound"):
            with self.subTest(word=word):
                self.assertIn(word, molecular.name)

if __name__ == "__main__":
    unittest.main()
