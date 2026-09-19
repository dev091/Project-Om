"""Cycle 8 adversarial acceptance tests for the public evidence contract.

These tests encode the fail-closed semantics required after the Cycle 7 review.
They deliberately exercise only public record/ledger APIs.  A rejected attack
may raise during construction or during summary/validation; either boundary is
acceptable, provided no promoted claim escapes as valid evidence.
"""

import unittest

from src.brahma.schemas import ContradictionRecord, ResearchAssumption
from src.council.evidence import (
    ClaimLedger,
    ClaimRecord,
    EvidenceGrade,
    EvidenceModality,
    EvidenceRecord,
    SourceRecord,
    SupportRecord,
)


class EvidenceRedTeamCycle8Tests(unittest.TestCase):
    """Negative cases AI-CTR-001..012 plus bounded positive controls."""

    CLAIM_ID = "CLM:CYCLE8:TARGET:v1"
    SOURCE_ID = "SRC:CYCLE8:PRIMARY:v1"
    SUPPORT_ID = "SUP:CYCLE8:PRIMARY:v1"

    def _source(self) -> SourceRecord:
        return SourceRecord(
            self.SOURCE_ID,
            "NIST Chemistry WebBook, water formation enthalpy reference",
            locator="https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=1",
            notes="Primary reference record; accessed 2026-09-10.",
        )

    def _support(
        self,
        *,
        modality: EvidenceModality = EvidenceModality.SOURCE_REPORT,
        independently_corroborated: bool = False,
    ) -> SupportRecord:
        return SupportRecord(
            self.SUPPORT_ID,
            self.CLAIM_ID,
            self.SOURCE_ID,
            modality,
            independently_corroborated=independently_corroborated,
        )

    def _promoted_claim(self, **changes) -> ClaimRecord:
        values = {
            "claim_id": self.CLAIM_ID,
            "statement": "A bounded source-backed reference value is reported.",
            "grade": EvidenceGrade.FRONTIER,
            "support_ids": (self.SUPPORT_ID,),
            "falsification_criteria": (
                "Reject if the cited record does not report the bounded value."
            ),
        }
        values.update(changes)
        return ClaimRecord(**values)

    def _assert_attack_rejected(self, build_or_observe) -> None:
        """Accept any public fail-closed exception, but never silent acceptance."""

        with self.assertRaises((ValueError, TypeError, AttributeError)):
            build_or_observe()

    def _assert_not_independently_corroborated(self, build_ledger) -> None:
        """A typed rejection or a derived false result both fail closed."""

        try:
            ledger = build_ledger()
        except (ValueError, TypeError, AttributeError):
            return
        summary = ledger.verification_summary()
        self.assertEqual(summary["independently_corroborated"], 0)
        self.assertEqual(summary["corroboration_fraction"], 0.0)

    def test_positive_complete_source_graph_is_accepted(self):
        ledger = ClaimLedger(
            sources=[self._source()],
            claims=[self._promoted_claim()],
            supports=[self._support()],
        )
        summary = ledger.verification_summary()
        self.assertEqual(summary["missing_sources"], [])
        self.assertEqual(summary["unsupported_claims"], [])

    def test_positive_modeled_output_stays_explicitly_non_demonstrated(self):
        claim = ClaimRecord(
            self.CLAIM_ID,
            "A software model produced a bounded analytical output.",
            EvidenceGrade.FRONTIER,
            support_ids=(self.SUPPORT_ID,),
            falsification_criteria=(
                "Reject if the declared model and inputs do not reproduce the output."
            ),
        )
        ledger = ClaimLedger(
            sources=[self._source()],
            claims=[claim],
            supports=[self._support(modality=EvidenceModality.MODEL_INFERENCE)],
        )
        self.assertEqual(ledger.claims[0].grade, EvidenceGrade.FRONTIER)
        self.assertNotEqual(ledger.claims[0].grade, EvidenceGrade.DEMONSTRATED)

    def test_ai_ctr_001_reverse_support_link_is_mandatory(self):
        def attack():
            claim = self._promoted_claim(support_ids=())
            ledger = ClaimLedger(
                sources=[self._source()],
                claims=[claim],
                supports=[self._support()],
            )
            return ledger.verification_summary()

        self._assert_attack_rejected(attack)

    def test_ai_ctr_002_reverse_assumption_link_is_mandatory(self):
        assumption = ResearchAssumption(
            "A phase-boundary assumption affects the claim.",
            rationale="The primary source specifies a bounded reference state.",
            critical=True,
            assumption_id="ASM:CYCLE8:PHASE:v1",
            claim_ids=(self.CLAIM_ID,),
            source_ids=(self.SOURCE_ID,),
        )

        def attack():
            ledger = ClaimLedger(
                sources=[self._source()],
                claims=[self._promoted_claim(assumption_ids=())],
                supports=[self._support()],
                assumptions=[assumption],
            )
            return ledger.verification_summary()

        self._assert_attack_rejected(attack)

    def test_ai_ctr_003_reverse_contradiction_link_is_mandatory(self):
        contradiction = ContradictionRecord(
            claim=self.CLAIM_ID,
            conflicting_claim="The reported reference state is not applicable.",
            contradiction_id="CTR:CYCLE8:PHASE:v1",
            claim_ids=(self.CLAIM_ID,),
            source_ids=(self.SOURCE_ID,),
            dissent="Applicability remains unresolved.",
        )

        def attack():
            ledger = ClaimLedger(
                sources=[self._source()],
                claims=[
                    ClaimRecord(
                        self.CLAIM_ID,
                        "A bounded but unresolved reference interpretation.",
                        EvidenceGrade.SPECULATIVE,
                        support_ids=(self.SUPPORT_ID,),
                        contradiction_ids=(),
                    )
                ],
                supports=[self._support()],
                contradictions=[contradiction],
            )
            return ledger.verification_summary()

        self._assert_attack_rejected(attack)

    def test_ai_ctr_004_legacy_agent_assertion_cannot_be_demonstrated(self):
        self._assert_attack_rejected(
            lambda: ClaimLedger(
                records=[
                    EvidenceRecord(
                        "fabricated pathway exists",
                        "agent assertion",
                        EvidenceModality.SOURCE_REPORT,
                        EvidenceGrade.DEMONSTRATED,
                    )
                ]
            ).verification_summary()
        )

    def test_ai_ctr_005_single_self_attested_corroboration_is_not_independent(self):
        self._assert_not_independently_corroborated(
            lambda: ClaimLedger(
                sources=[self._source()],
                claims=[self._promoted_claim()],
                supports=[self._support(independently_corroborated=True)],
            )
        )

    def test_ai_ctr_006_model_output_cannot_be_promoted_to_demonstrated(self):
        self._assert_attack_rejected(
            lambda: ClaimLedger(
                sources=[self._source()],
                claims=[self._promoted_claim(grade=EvidenceGrade.DEMONSTRATED)],
                supports=[self._support(modality=EvidenceModality.MODEL_INFERENCE)],
            ).verification_summary()
        )

    def test_ai_ctr_007_resolution_without_resolution_evidence_is_rejected(self):
        contradiction_id = "CTR:CYCLE8:UNEVIDENCED:v1"

        def attack():
            contradiction = ContradictionRecord(
                claim=self.CLAIM_ID,
                conflicting_claim="An incompatible endpoint is also asserted.",
                resolution_status="RESOLVED",
                contradiction_id=contradiction_id,
                claim_ids=(self.CLAIM_ID,),
            )
            return ClaimLedger(
                sources=[self._source()],
                claims=[self._promoted_claim(contradiction_ids=(contradiction_id,))],
                supports=[self._support()],
                contradictions=[contradiction],
            ).verification_summary()

        self._assert_attack_rejected(attack)

    def test_ai_ctr_008_post_init_mutation_cannot_bypass_validation(self):
        ledger = ClaimLedger()

        def attack():
            ledger.claims.append(
                ClaimRecord(
                    "CLM:CYCLE8:MUTATED:v1",
                    "Unsupported demonstrated claim inserted after validation.",
                    EvidenceGrade.DEMONSTRATED,
                )
            )
            return ledger.verification_summary()

        self._assert_attack_rejected(attack)

    def test_ai_ctr_009_trailing_separator_is_not_a_canonical_identifier(self):
        with self.assertRaises(ValueError):
            ClaimRecord("CLM:CYCLE8:", "Non-canonical identifier payload.")

    def test_ai_ctr_010_duplicate_citation_aliases_are_not_independent_sources(self):
        source_a = SourceRecord(
            "SRC:CYCLE8:ALIAS_A:v1",
            "Same primary record",
            locator="https://example.invalid/primary-record",
        )
        source_b = SourceRecord(
            "SRC:CYCLE8:ALIAS_B:v1",
            "Same primary record",
            locator="https://example.invalid/primary-record",
        )
        supports = [
            SupportRecord(
                "SUP:CYCLE8:ALIAS_A:v1",
                self.CLAIM_ID,
                source_a.source_id,
                EvidenceModality.SOURCE_REPORT,
                independently_corroborated=True,
            ),
            SupportRecord(
                "SUP:CYCLE8:ALIAS_B:v1",
                self.CLAIM_ID,
                source_b.source_id,
                EvidenceModality.SOURCE_REPORT,
                independently_corroborated=True,
            ),
        ]
        claim = self._promoted_claim(
            support_ids=tuple(support.support_id for support in supports)
        )
        self._assert_not_independently_corroborated(
            lambda: ClaimLedger(
                sources=[source_a, source_b], claims=[claim], supports=supports
            )
        )

    def test_ai_ctr_011_critical_assumption_needs_rationale_and_source(self):
        assumption_id = "ASM:CYCLE8:CRITICAL:v1"
        assumption = ResearchAssumption(
            "A critical unstated boundary controls the conclusion.",
            critical=True,
            assumption_id=assumption_id,
            claim_ids=(self.CLAIM_ID,),
        )

        self._assert_attack_rejected(
            lambda: ClaimLedger(
                sources=[self._source()],
                claims=[self._promoted_claim(assumption_ids=(assumption_id,))],
                supports=[self._support()],
                assumptions=[assumption],
            ).verification_summary()
        )

    def test_ai_ctr_012_agent_assertion_is_not_a_locatable_primary_source(self):
        def attack():
            source = SourceRecord("SRC:CYCLE8:AGENT:v1", "agent assertion")
            support = SupportRecord(
                "SUP:CYCLE8:AGENT:v1",
                self.CLAIM_ID,
                source.source_id,
                EvidenceModality.SOURCE_REPORT,
            )
            claim = self._promoted_claim(support_ids=(support.support_id,))
            return ClaimLedger(
                sources=[source],
                claims=[claim],
                supports=[support],
            ).verification_summary()

        self._assert_attack_rejected(attack)


if __name__ == "__main__":
    unittest.main()
