"""Council teams supply Brahma's seeds, from evidence they declare they own.

Brahma generated only from seeds a caller handed it, so "the system proposes
a pathway" was still done by whoever called the system. This closes that: a
domain team supplies seeds derived from claims in the evidence index, and the
router decides which teams are asked.

Two rules make this honest rather than a plausible-looking pipeline.

**Ownership is declared, never inferred.** A team states which `CLM:` ids it
is responsible for. Nothing reads a claim's `statement` to guess whose domain
it belongs to -- that is the promotion-from-unstructured-text failure the
evidence layer exists to prevent, and a claim whose prose says "quantum" is
not thereby a quantum team's claim.

**A claim with no substantive support yields nothing.** A seed carries an
assumption that links a source, so a claim the index cannot resolve to a
source cannot become one. Absence of evidence produces absence of seeds, and
says so.
"""

import unittest

from src.brahma.generation import Kalpa, PathwayGenerator
from src.council.evidence import (
    ClaimRecord,
    EvidenceIndex,
    EvidenceModality,
    SourceAttestation,
    SourceRecord,
    SupportEdge,
)
from src.council.registry import CouncilRegistry
from src.council.router import CouncilRouter
from src.council.seeds import (
    CouncilSeedRegistry,
    SeedCharter,
    TeamSeedSource,
)

CHEM = "chemistry_molecular"
QUANT = "quantum_foundations_qft"


def index_with(*, supported=True, sourced=True):
    """An index holding CLM:WAT:ENTHALPY:v1, optionally supported and sourced."""
    sources = (
        [
            SourceRecord(
                source_id="SRC:WAT:PNA:PERIODIC:v1",
                citation="periodic table",
                attestation=SourceAttestation.IDENTIFIER_ONLY,
            )
        ]
        if sourced
        else []
    )
    claims = [
        ClaimRecord(
            claim_id="CLM:WAT:ENTHALPY:v1",
            statement="the standard enthalpy of formation of water is negative",
        )
    ]
    edges = (
        [
            SupportEdge(
                claim_id="CLM:WAT:ENTHALPY:v1",
                source_id="SRC:WAT:PNA:PERIODIC:v1",
                modality=EvidenceModality.CALCULATION,
            )
        ]
        if (supported and sourced)
        else []
    )
    return EvidenceIndex(sources=sources, claims=claims, edges=edges)


def charter(team_id=CHEM, claim_ids=("CLM:WAT:ENTHALPY:v1",), shape="thermochemical"):
    return SeedCharter(team_id=team_id, claim_ids=claim_ids, shape=shape)


class OwnershipIsDeclaredTests(unittest.TestCase):
    """Nothing reads a statement to decide whose claim it is."""

    def test_a_team_only_sees_the_claims_its_charter_names(self):
        source = TeamSeedSource(charter(claim_ids=("CLM:WAT:ENTHALPY:v1",)))
        seeds, reasons = source.seeds_for(index_with())
        self.assertEqual([s.seed_id for s in seeds], ["CLM:WAT:ENTHALPY:v1"])
        self.assertEqual(reasons, ())

    def test_a_claim_outside_the_charter_is_not_claimed(self):
        source = TeamSeedSource(charter(claim_ids=("CLM:OTHER:THING:v1",)))
        seeds, reasons = source.seeds_for(index_with())
        self.assertEqual(seeds, ())
        self.assertTrue(any("not in the index" in r for r in reasons))

    def test_a_matching_word_in_the_statement_confers_nothing(self):
        """The statement says 'water'; the quantum team still owns nothing."""
        source = TeamSeedSource(SeedCharter(team_id=QUANT, claim_ids=(), shape="qft"))
        seeds, reasons = source.seeds_for(index_with())
        self.assertEqual(seeds, ())
        self.assertTrue(any("charters no claim" in r for r in reasons))

    def test_a_charter_must_name_a_declared_team(self):
        with self.assertRaises(ValueError) as caught:
            SeedCharter(team_id="quantum_gravity_division", claim_ids=(), shape="x")
        self.assertIn("not declared", str(caught.exception))

    def test_a_charter_rejects_a_malformed_claim_id(self):
        for bad in ("WAT:ENTHALPY:v1", "CLM:WAT", "", "CLM:WAT:ENTHALPY"):
            with self.subTest(claim_id=bad):
                with self.assertRaises(ValueError):
                    SeedCharter(team_id=CHEM, claim_ids=(bad,), shape="x")


class EvidenceIsRequiredTests(unittest.TestCase):
    """A claim the index cannot resolve to a source yields no seed."""

    def test_an_unsupported_claim_yields_no_seed(self):
        source = TeamSeedSource(charter())
        seeds, reasons = source.seeds_for(index_with(supported=False))
        self.assertEqual(seeds, ())
        self.assertTrue(any("no substantive support" in r for r in reasons))

    def test_a_supported_claim_yields_a_sourced_seed(self):
        source = TeamSeedSource(charter())
        seeds, _ = source.seeds_for(index_with())
        self.assertEqual(len(seeds), 1)
        self.assertTrue(seeds[0].is_sourced)
        # R3 normalises source_ids to a tuple on construction.
        self.assertEqual(
            tuple(seeds[0].assumption.source_ids), ("SRC:WAT:PNA:PERIODIC:v1",)
        )

    def test_an_empty_index_yields_nothing_and_says_so(self):
        source = TeamSeedSource(charter())
        seeds, reasons = source.seeds_for(EvidenceIndex())
        self.assertEqual(seeds, ())
        self.assertTrue(reasons)

    def test_the_seed_carries_the_teams_declared_shape(self):
        source = TeamSeedSource(charter(shape="thermochemical"))
        seeds, _ = source.seeds_for(index_with())
        self.assertEqual(seeds[0].shape, "thermochemical")


class RoutingDecidesWhoIsAskedTests(unittest.TestCase):
    """The existing router picks the teams; only those teams contribute."""

    def setUp(self):
        self.registry = CouncilSeedRegistry(
            router=CouncilRouter(CouncilRegistry()),
            sources=[
                TeamSeedSource(charter(team_id=CHEM)),
                TeamSeedSource(
                    SeedCharter(team_id=QUANT, claim_ids=(), shape="qft")
                ),
            ],
        )

    def test_a_chemistry_question_collects_the_chemistry_seed(self):
        seeds, _ = self.registry.seeds_for(
            "what is the reaction enthalpy of this compound?", index_with()
        )
        self.assertEqual([s.seed_id for s in seeds], ["CLM:WAT:ENTHALPY:v1"])

    def test_an_unrouted_team_contributes_nothing(self):
        seeds, reasons = self.registry.seeds_for(
            "does this quantum field decoherence bound hold?", index_with()
        )
        self.assertEqual(seeds, ())
        self.assertTrue(any(CHEM not in r for r in reasons))

    def test_two_sources_for_one_team_are_refused(self):
        with self.assertRaises(ValueError) as caught:
            CouncilSeedRegistry(
                router=CouncilRouter(CouncilRegistry()),
                sources=[TeamSeedSource(charter()), TeamSeedSource(charter())],
            )
        self.assertIn("more than one seed source", str(caught.exception))

    def test_reasons_name_the_team_that_produced_nothing(self):
        _, reasons = self.registry.seeds_for(
            "what is the reaction enthalpy of this compound?",
            index_with(supported=False),
        )
        self.assertTrue(any(CHEM in r for r in reasons))


class EndToEndThroughBrahmaTests(unittest.TestCase):
    """The point of all of it: a pathway the system derived, not one handed in."""

    def test_a_pathway_is_generated_from_council_evidence(self):
        registry = CouncilSeedRegistry(
            router=CouncilRouter(CouncilRegistry()),
            sources=[TeamSeedSource(charter())],
        )
        seeds, _ = registry.seeds_for(
            "what is the reaction enthalpy of this compound?", index_with()
        )
        report = PathwayGenerator().generate(seeds, Kalpa(max_pathways=3, cycle_id="K1"))
        self.assertEqual(len(report.pathways), 1)
        self.assertEqual(report.pathways[0].pathway_id, "K1:CLM:WAT:ENTHALPY:v1")
        self.assertTrue(report.pathways[0].assumptions[0].source_ids)

    def test_no_evidence_means_no_pathway_and_a_stated_reason(self):
        registry = CouncilSeedRegistry(
            router=CouncilRouter(CouncilRegistry()),
            sources=[TeamSeedSource(charter())],
        )
        seeds, reasons = registry.seeds_for(
            "what is the reaction enthalpy of this compound?",
            index_with(supported=False),
        )
        report = PathwayGenerator().generate(seeds, Kalpa(max_pathways=3, cycle_id="K1"))
        self.assertEqual(report.pathways, ())
        self.assertTrue(reasons)
        self.assertTrue(report.reasons)


class SupportMustBeSubstantiveTests(unittest.TestCase):
    """A SPECULATION edge is an edge. It is not support."""

    def index_with_speculation_only(self):
        return EvidenceIndex(
            sources=[
                SourceRecord(
                    source_id="SRC:WAT:PNA:PERIODIC:v1", citation="periodic table"
                )
            ],
            claims=[
                ClaimRecord(
                    claim_id="CLM:WAT:ENTHALPY:v1",
                    statement="the enthalpy of formation of water is negative",
                )
            ],
            edges=[
                SupportEdge(
                    claim_id="CLM:WAT:ENTHALPY:v1",
                    source_id="SRC:WAT:PNA:PERIODIC:v1",
                    modality=EvidenceModality.SPECULATION,
                )
            ],
        )

    def test_a_speculation_edge_does_not_back_a_seed(self):
        seeds, reasons = TeamSeedSource(charter()).seeds_for(
            self.index_with_speculation_only()
        )
        self.assertEqual(seeds, ())
        self.assertTrue(any("no substantive support" in r for r in reasons))

    def test_a_calculation_edge_does_back_a_seed(self):
        seeds, _ = TeamSeedSource(charter()).seeds_for(index_with())
        self.assertEqual(len(seeds), 1)


class OneClaimHasOneOwnerTests(unittest.TestCase):
    """A claim id keys everything downstream, so it cannot be owned twice."""

    def test_a_charter_cannot_name_one_claim_twice(self):
        with self.assertRaises(ValueError) as caught:
            SeedCharter(
                team_id=CHEM,
                claim_ids=("CLM:WAT:ENTHALPY:v1", "CLM:WAT:ENTHALPY:v1"),
                shape="thermochemical",
            )
        self.assertIn("more than once", str(caught.exception))

    def test_two_routed_teams_chartering_one_claim_do_not_collide(self):
        """Both are routed for a water question; the second is refused, loudly."""
        registry = CouncilSeedRegistry(
            router=CouncilRouter(CouncilRegistry()),
            sources=[
                TeamSeedSource(charter(team_id=CHEM)),
                TeamSeedSource(
                    SeedCharter(
                        team_id="thermo_energy_statistical",
                        claim_ids=("CLM:WAT:ENTHALPY:v1",),
                        shape="thermodynamic",
                    )
                ),
            ],
        )
        seeds, reasons = registry.seeds_for(
            "what entropy and heat accounting applies to this reaction enthalpy?",
            index_with(),
        )
        ids = [s.seed_id for s in seeds]
        self.assertEqual(len(set(ids)), len(ids), f"colliding seed ids: {ids}")
        self.assertEqual(len(ids), 1)
        self.assertTrue(
            any("already supplied by another routed team" in r for r in reasons),
            reasons,
        )


if __name__ == "__main__":
    unittest.main()
