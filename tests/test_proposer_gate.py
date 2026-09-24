"""A model may cite, never mint -- and an unmeasured one is refused outright.

`providers.py` declared Hermes and Jev and nothing consumed a declaration, so
there was nowhere for either to plug in. This is that seam, and these tests
pin the three rules that make it narrow enough to be safe:

  a proposal carries no grade          (the proposer does not judge its own work)
  every cited source is already held   (an invented citation is the worst case)
  an unmeasured proposer is refused    (the sign of its effect is unknown)
"""

import unittest

from src.council.evidence import (
    ClaimRecord,
    EvidenceIndex,
    EvidenceModality,
    SourceAttestation,
    SourceRecord,
    SupportEdge,
)
from src.council.panel import MeasuredRate
from src.runtime.proposer import (
    EvidenceProposal,
    ProposalGate,
    ProposalReview,
    ProposalVerdict,
    proposer_readiness,
)

HELD = "SRC:WAT:PNA:PERIODIC:v1"
UNHELD = "SRC:WAT:INVENTED:PLAUSIBLE:v1"
BARE = "SRC:WAT:DOI:NAMEONLY:v1"


def attested(source_id=HELD):
    """A source with custody of bytes recorded, not merely a name.

    `SourceRecord` defaults to IDENTIFIER_ONLY, so the obvious fixture is the
    weakest kind of source there is. Building the index with that default
    made every admission test fail on the attestation rule rather than on
    the rule it was written for.
    """
    return SourceRecord(
        source_id=source_id,
        citation="IUPAC atomic weights",
        attestation=SourceAttestation.CONTENT_HASH_RECORDED,
        content_sha256="a" * 64,
        retrieved_at="2026-09-01",
    )


def index():
    return EvidenceIndex(
        sources=[attested()],
        claims=[
            ClaimRecord(
                claim_id="CLM:WAT:MOLECULAR:v1",
                statement="water is one oxygen and two hydrogen atoms",
            )
        ],
        edges=[
            SupportEdge(
                claim_id="CLM:WAT:MOLECULAR:v1",
                source_id=HELD,
                modality=EvidenceModality.CALCULATION,
            )
        ],
    )


def proposal(claim_id="CLM:WAT:BOILING:v1", sources=(HELD,), by="hermes-agent"):
    return EvidenceProposal(
        claim_id=claim_id,
        statement="water boils at 373.15 K at one standard atmosphere",
        source_ids=tuple(sources),
        proposed_by=by,
    )


def measured(failures=1, trials=200):
    return MeasuredRate(failures, trials, "hermes false-proposal rate")


class AProposalCannotGradeItselfTests(unittest.TestCase):
    """The proposer is in the generate zone. Grading is the reviewer's job."""

    def test_a_proposal_has_no_evidence_grade_field(self):
        self.assertNotIn("evidence_state", EvidenceProposal.__dataclass_fields__)
        self.assertNotIn("grade", EvidenceProposal.__dataclass_fields__)
        self.assertNotIn("verdict", EvidenceProposal.__dataclass_fields__)

    def test_a_grade_cannot_be_smuggled_in_as_a_field(self):
        with self.assertRaises(TypeError):
            EvidenceProposal(
                claim_id="CLM:A:B:v1", statement="s", source_ids=(HELD,),
                proposed_by="x", evidence_state="DEMONSTRATED",
            )

    def test_a_proposal_names_who_made_it(self):
        for blank in ("", "   "):
            with self.subTest(proposed_by=blank):
                with self.assertRaises(ValueError) as caught:
                    proposal(by=blank)
                self.assertIn("cannot be audited", str(caught.exception))

    def test_a_malformed_claim_id_is_refused(self):
        for bad in ("WAT:X:v1", "CLM:WAT", "", "CLM:WAT:X"):
            with self.subTest(claim_id=bad):
                with self.assertRaises(ValueError):
                    proposal(claim_id=bad)

    def test_a_bare_string_is_not_a_list_of_sources(self):
        """tuple('SRC:A') is one id per character, which would pass silently."""
        with self.assertRaises(ValueError) as caught:
            EvidenceProposal(
                claim_id="CLM:A:B:v1", statement="s",
                source_ids=HELD, proposed_by="x",
            )
        self.assertIn("one id per character", str(caught.exception))

    def test_citing_one_source_twice_is_not_corroboration(self):
        with self.assertRaises(ValueError) as caught:
            proposal(sources=(HELD, HELD))
        self.assertIn("not corroboration", str(caught.exception))


class UnmeasuredProposersAreRefusedTests(unittest.TestCase):
    """Wiring a provider up changes nothing on its own."""

    def test_no_measurement_means_no_admission(self):
        review = ProposalGate(index()).review(proposal())
        self.assertIs(review.verdict, ProposalVerdict.REFUSED)
        self.assertFalse(review.verdict.permits_use)

    def test_the_refusal_says_the_sign_is_unknown(self):
        reason = ProposalGate(index()).review(proposal()).reason
        self.assertIn("including its sign", reason)
        self.assertIn("fidelity-calibration", reason)

    def test_a_bare_float_is_not_a_measurement(self):
        with self.assertRaises(ValueError) as caught:
            ProposalGate(index(), proposer_fidelity=0.01)
        self.assertIn("carries no interval", str(caught.exception))

    def test_a_rate_whose_bound_exceeds_the_ceiling_is_refused(self):
        """The bound decides, not the point estimate.

        1/20 is a 5% point estimate, which would sit exactly at a 5%
        ceiling; its upper bound is 23.61%.
        """
        rate = MeasuredRate(1, 20, "noisy proposer")
        self.assertAlmostEqual(rate.point, 0.05, places=12)
        self.assertGreater(rate.upper, 0.05)
        review = ProposalGate(index(), rate).review(proposal())
        self.assertIs(review.verdict, ProposalVerdict.REFUSED)
        self.assertIn("The bound decides", review.reason)

    def test_a_well_measured_proposer_is_admitted(self):
        review = ProposalGate(index(), measured()).review(proposal())
        self.assertIs(review.verdict, ProposalVerdict.ADMITTED)

    def test_a_gate_with_no_index_is_refused_at_construction(self):
        with self.assertRaises(ValueError) as caught:
            ProposalGate(None, measured())
        self.assertIn("every invented source", str(caught.exception))

    def test_an_impossible_ceiling_is_refused(self):
        for ceiling in (0.0, 1.0, -0.1, 4.0):
            with self.subTest(ceiling=ceiling):
                with self.assertRaises(ValueError):
                    ProposalGate(index(), measured(), ceiling)


class AProposerMayCiteNeverMintTests(unittest.TestCase):
    def gate(self):
        return ProposalGate(index(), measured())

    def test_an_invented_source_is_refused(self):
        review = self.gate().review(proposal(sources=(UNHELD,)))
        self.assertIs(review.verdict, ProposalVerdict.REFUSED)
        self.assertIn("may cite, never mint", review.reason)
        self.assertIn(UNHELD, review.reason)

    def test_one_invented_source_among_real_ones_still_refuses(self):
        review = self.gate().review(proposal(sources=(HELD, UNHELD)))
        self.assertIs(review.verdict, ProposalVerdict.REFUSED)

    def test_a_proposal_with_no_source_is_refused(self):
        review = self.gate().review(proposal(sources=()))
        self.assertIs(review.verdict, ProposalVerdict.REFUSED)
        self.assertIn("cites no source", review.reason)

    def test_an_identifier_only_source_cannot_support_a_claim(self):
        """A name and a citation string are not custody of bytes."""
        bare = SourceRecord(source_id=BARE, citation="a DOI someone typed")
        self.assertTrue(bare.is_identifier_only)
        held = EvidenceIndex(sources=[attested(), bare], claims=[], edges=[])
        review = ProposalGate(held, measured()).review(proposal(sources=(BARE,)))
        self.assertIs(review.verdict, ProposalVerdict.REFUSED)
        self.assertIn("identifier-only", review.reason)

    def test_re_asserting_a_held_claim_is_refused(self):
        review = self.gate().review(proposal(claim_id="CLM:WAT:MOLECULAR:v1"))
        self.assertIs(review.verdict, ProposalVerdict.REFUSED)
        self.assertIn("already in the index", review.reason)


class TheGateRulesAndDoesNotWriteTests(unittest.TestCase):
    """Reading and writing in one call is the zone collapse this prevents."""

    def test_an_admitted_proposal_is_not_added_to_the_index(self):
        held = index()
        before = len(held.claims)
        review = ProposalGate(held, measured()).review(proposal())
        self.assertIs(review.verdict, ProposalVerdict.ADMITTED)
        self.assertEqual(len(held.claims), before)
        self.assertFalse(held.has_claim(review.proposal.claim_id))

    def test_every_proposal_is_reviewed_even_after_a_refusal(self):
        """A refused record and its reason are what the next cycle learns."""
        reviews = ProposalGate(index(), measured()).review_all([
            proposal(claim_id="CLM:A:ONE:v1", sources=(UNHELD,)),
            proposal(claim_id="CLM:A:TWO:v1"),
        ])
        self.assertEqual(len(reviews), 2)
        self.assertIs(reviews[0].verdict, ProposalVerdict.REFUSED)
        self.assertIs(reviews[1].verdict, ProposalVerdict.ADMITTED)

    def test_a_verdict_without_a_reason_is_refused(self):
        with self.assertRaises(ValueError) as caught:
            ProposalReview(proposal(), ProposalVerdict.REFUSED, "  ")
        self.assertIn("cannot teach the next cycle", str(caught.exception))

    def test_a_bare_string_is_not_a_list_of_proposals(self):
        with self.assertRaises(ValueError):
            ProposalGate(index(), measured()).review_all("CLM:A:B:v1")


class ReadinessIsReportedHonestlyTests(unittest.TestCase):
    def test_neither_model_is_provisioned_here(self):
        for name in ("jev-structured-decision", "hermes-agent"):
            with self.subTest(provider=name):
                report = proposer_readiness(name)
                self.assertFalse(report["provisioned"])
                self.assertFalse(report["admits_proposals"])

    def test_jev_needs_credentials_and_hermes_needs_a_binary(self):
        jev = proposer_readiness("jev-structured-decision")
        self.assertIn("OM_JEV_API_KEY", jev["required_env"])
        self.assertEqual(jev["locality"], "external")

        hermes = proposer_readiness("hermes-agent")
        self.assertEqual(hermes["required_env"], ())
        self.assertIn("ollama", hermes["required_binaries"])
        self.assertEqual(hermes["locality"], "local")

    def test_provisioning_alone_would_not_admit_anything(self):
        """The two conditions are separate and both are open."""
        for name in ("jev-structured-decision", "hermes-agent"):
            with self.subTest(provider=name):
                self.assertFalse(proposer_readiness(name)["fidelity_measured"])

    def test_an_undeclared_provider_is_refused(self):
        with self.assertRaises(ValueError) as caught:
            proposer_readiness("gpt-whatever")
        self.assertIn("not a declared provider", str(caught.exception))


class TheCycleStillRunsWithNoModelTests(unittest.TestCase):
    """Adding a seam must not put a model in the deterministic path."""

    def test_the_runner_and_cycle_do_not_import_the_proposer(self):
        from pathlib import Path

        for module in ("src/trimurti/autonomy.py", "src/trimurti/cycle.py"):
            source = Path(module).read_text(encoding="utf-8").lower()
            with self.subTest(module=module):
                self.assertNotIn("proposer", source)
                self.assertNotIn("providers", source)


if __name__ == "__main__":
    unittest.main()
