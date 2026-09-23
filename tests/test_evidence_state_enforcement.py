"""A pathway may not assert evidence it does not link to (Phase 1 exit gate).

`classify_blueprint` was already fail-closed on aggregation: an empty set
returns SPECULATIVE and a mixed set returns its most conservative member.
The input claim was not checked at all, so a pathway constructed as
DEMONSTRATED with zero sources classified as DEMONSTRATED. The classifier
faithfully propagated a claim nothing verified, and the Phase 1 exit gate
"feasibility classification is fail-closed" stayed partial for exactly that
reason.

The linkage this uses already exists: R3 gave `ResearchAssumption` a
`source_ids` field, and `CandidatePathway` carries assumptions. So the rule
is expressible on main without the evidence index from R2 (#255): a pathway
claiming more than SPECULATIVE must link at least one source through at
least one assumption.

It refuses at construction rather than downgrading at classification. A
silent downgrade would leave the over-assertion in the record and answer a
different question than the caller asked, which is the failure mode this
project keeps hitting. Refusing is loud and happens at the point the false
claim is made.
"""

import unittest

from src.brahma.feasibility import classify_blueprint
from src.brahma.schemas import (
    CandidatePathway,
    EvidenceState,
    ResearchAssumption,
)

#: Everything above SPECULATIVE is a claim about evidence and needs backing.
ASSERTED_STATES = (
    EvidenceState.DEMONSTRATED,
    EvidenceState.ENGINEERING_FEASIBLE,
    EvidenceState.FRONTIER,
)


def sourced_assumption(source_id: str = "SRC:WAT:PNA:PERIODIC:v1"):
    return ResearchAssumption(
        statement="water is H2O",
        rationale="periodic table",
        source_ids=[source_id],
    )


def unsourced_assumption():
    return ResearchAssumption(statement="assumed", rationale="none stated")


def pathway(state, assumptions=()):
    return CandidatePathway(
        pathway_id="P",
        name="p",
        description="d",
        evidence_state=state,
        assumptions=list(assumptions),
    )


class AssertionRequiresLinkageTests(unittest.TestCase):
    def test_an_asserted_state_with_no_assumptions_is_refused(self):
        for state in ASSERTED_STATES:
            with self.subTest(state=state.name):
                with self.assertRaises(ValueError) as caught:
                    pathway(state)
                self.assertIn("links no source", str(caught.exception))
                self.assertIn(state.name, str(caught.exception))

    def test_an_asserted_state_with_only_unsourced_assumptions_is_refused(self):
        for state in ASSERTED_STATES:
            with self.subTest(state=state.name):
                with self.assertRaises(ValueError):
                    pathway(state, [unsourced_assumption()])

    def test_one_sourced_assumption_is_enough_to_assert(self):
        for state in ASSERTED_STATES:
            with self.subTest(state=state.name):
                built = pathway(state, [sourced_assumption()])
                self.assertIs(built.evidence_state, state)

    def test_a_sourced_assumption_among_unsourced_ones_still_counts(self):
        built = pathway(
            EvidenceState.DEMONSTRATED,
            [unsourced_assumption(), sourced_assumption(), unsourced_assumption()],
        )
        self.assertIs(built.evidence_state, EvidenceState.DEMONSTRATED)


class SpeculativeStaysFreeTests(unittest.TestCase):
    """SPECULATIVE asserts nothing, so it needs nothing. That is the default."""

    def test_speculative_needs_no_sources(self):
        built = pathway(EvidenceState.SPECULATIVE)
        self.assertIs(built.evidence_state, EvidenceState.SPECULATIVE)

    def test_the_default_state_is_speculative(self):
        built = CandidatePathway(pathway_id="P", name="p", description="d",
                                 evidence_state=EvidenceState.SPECULATIVE)
        self.assertIs(built.evidence_state, EvidenceState.SPECULATIVE)


class ClassificationCannotSeeAnUnbackedClaimTests(unittest.TestCase):
    """The gate itself: the classifier can no longer be handed a false claim."""

    def test_a_demonstrated_classification_now_requires_a_source(self):
        backed = pathway(EvidenceState.DEMONSTRATED, [sourced_assumption()])
        self.assertIs(classify_blueprint([backed]), EvidenceState.DEMONSTRATED)
        # And the unbacked form cannot reach the classifier at all.
        with self.assertRaises(ValueError):
            classify_blueprint([pathway(EvidenceState.DEMONSTRATED)])

    def test_aggregation_stays_fail_closed(self):
        """The half that already worked must not regress."""
        self.assertIs(classify_blueprint([]), EvidenceState.SPECULATIVE)
        mixed = [
            pathway(EvidenceState.DEMONSTRATED, [sourced_assumption()]),
            pathway(EvidenceState.SPECULATIVE),
        ]
        self.assertIs(classify_blueprint(mixed), EvidenceState.SPECULATIVE)


class SourceIdIsNotProofTests(unittest.TestCase):
    """This gate is about linkage, and linkage alone. Say so out loud.

    Resolving a `SRC:` id proves somebody registered a record under that name
    -- nothing about the source's existence, retrieval, authenticity or
    correctness. R2 (#255) adds attestation levels that distinguish a bare
    identifier from an authenticated body. Until that lands, a linked source
    is a label, and this rule stops an *unlinked* claim, not an unverified
    one.
    """

    def test_a_well_formed_id_in_prose_does_not_count_as_a_source(self):
        prose = ResearchAssumption(
            statement="see SRC:WAT:PNA:PERIODIC:v1 for details",
            rationale="mentions an id in free text",
        )
        with self.assertRaises(ValueError):
            pathway(EvidenceState.DEMONSTRATED, [prose])


class EvidenceStateMustBeTheEnumTests(unittest.TestCase):
    """The state must be an `EvidenceState` member, not a lookalike.

    `EvidenceState` subclasses `str`, so a raw `"DEMONSTRATED"` compares and
    orders like the member almost everywhere. `classify_blueprint` honours it
    and returns DEMONSTRATED. But an independent review of PR #255 found that
    `state_overreach()` skips any pathway whose state is not an
    `EvidenceState` instance, so a raw string is classified as a strong claim
    while being silently excluded from the check that names over-assertion.

    The first version of the linkage guard here made it worse: it tested
    `is not EvidenceState.SPECULATIVE`, which a raw string passes, and then
    formatted `self.evidence_state.name` — raising AttributeError instead of
    the ValueError the rule promises. A guard that crashes on the input it
    exists to reject is not a guard.
    """

    LOOKALIKES = ("DEMONSTRATED", "SPECULATIVE", "", "demonstrated", 1, None)

    def test_a_lookalike_state_is_refused_with_a_clear_error(self):
        for value in self.LOOKALIKES:
            with self.subTest(value=repr(value)):
                with self.assertRaises(ValueError) as caught:
                    CandidatePathway(
                        pathway_id="P",
                        name="p",
                        description="d",
                        evidence_state=value,
                        assumptions=[sourced_assumption()],
                    )
                self.assertIn("EvidenceState", str(caught.exception))

    def test_a_lookalike_is_refused_even_with_no_assumptions(self):
        """Must be a ValueError, not the AttributeError the first guard gave."""
        with self.assertRaises(ValueError):
            CandidatePathway(
                pathway_id="P", name="p", description="d",
                evidence_state="DEMONSTRATED",
            )

    def test_the_real_members_still_construct(self):
        for state in EvidenceState:
            with self.subTest(state=state.name):
                assumptions = (
                    [] if state is EvidenceState.SPECULATIVE
                    else [sourced_assumption()]
                )
                built = pathway(state, assumptions)
                self.assertIs(built.evidence_state, state)


if __name__ == "__main__":
    unittest.main()
