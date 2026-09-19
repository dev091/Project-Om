"""Adversarial tests for the Phase 1 claim/evidence contract."""

from dataclasses import FrozenInstanceError
import unittest

from src.brahma.schemas import ContradictionRecord, ResearchAssumption
from src.council.evidence import (
    ClaimLedger,
    ClaimRecord,
    EvidenceGrade,
    GRADE_PROMOTION_CRITERIA,
    EvidenceModality,
    EvidenceRecord,
    SourceRecord,
    SupportRecord,
)


class EvidenceContractTests(unittest.TestCase):
    def setUp(self):
        self.source = SourceRecord(
            "SRC:NIST:REFERENCE:v1",
            "NIST reference record",
            locator="https://example.invalid/nist-reference",
        )
        self.second_source = SourceRecord(
            "SRC:IAPWS:REFERENCE:v1",
            "independent IAPWS reference record",
            locator="https://example.invalid/iapws-reference",
        )
        self.support = SupportRecord(
            "SUP:WATER:REFERENCE:v1",
            "CLM:WATER:REFERENCE:v1",
            self.source.source_id,
            EvidenceModality.OBSERVATION,
        )
        self.second_support = SupportRecord(
            "SUP:WATER:INDEPENDENT:v1",
            "CLM:WATER:REFERENCE:v1",
            self.second_source.source_id,
            EvidenceModality.OBSERVATION,
        )

    def test_modalities_are_explicit_and_exhaustive(self):
        self.assertEqual(
            {modality.value for modality in EvidenceModality},
            {
                "source_report",
                "observation",
                "calculation",
                "model_inference",
                "extrapolation",
                "speculation",
            },
        )

    def test_blank_and_malformed_ids_are_rejected(self):
        for identifier in (
            "", " ", "unknown", "SRC:", "CLM:wrong prefix", "CLM:A:",
            "CLM:A::v1", "CLM:A:-bad", "CLM:A:bad-",
        ):
            with self.subTest(identifier=identifier):
                with self.assertRaises(ValueError):
                    ClaimRecord(identifier, "bounded claim")
        with self.assertRaises(ValueError):
            SourceRecord("SRC:VALID:v1", " ")
        with self.assertRaises(ValueError):
            SupportRecord("SUP:VALID:v1", "CLM:VALID:v1", "missing-prefix", "observation")
        with self.assertRaises(ValueError):
            ResearchAssumption("bounded assumption", assumption_id="")
        with self.assertRaises(ValueError):
            ContradictionRecord("claim", "conflict", contradiction_id="")
        with self.assertRaises(ValueError):
            EvidenceRecord(
                "bounded claim",
                "source citation",
                "report",
                EvidenceGrade.SPECULATIVE,
                claim_id="",
            )

    def test_broken_links_are_rejected(self):
        claim = ClaimRecord(
            "CLM:WATER:REFERENCE:v1",
            "bounded reference claim",
            support_ids=(self.support.support_id,),
        )
        with self.assertRaisesRegex(ValueError, "unknown source"):
            ClaimLedger(claims=[claim], supports=[self.support])

    def test_complete_claim_to_source_contract_is_accepted(self):
        assumption = ResearchAssumption(
            "The reference scope matches the bounded claim.",
            assumption_id="ASM:WATER:REFERENCE:v1",
            claim_ids=("CLM:WATER:REFERENCE:v1",),
            source_ids=(self.source.source_id,),
        )
        claim = ClaimRecord(
            "CLM:WATER:REFERENCE:v1",
            "bounded reference claim",
            EvidenceGrade.DEMONSTRATED,
            support_ids=(self.support.support_id, self.second_support.support_id),
            assumption_ids=(assumption.assumption_id,),
            falsification_criteria="Reject if either cited observation is not independently reproducible.",
        )
        ledger = ClaimLedger(
            sources=[self.source, self.second_source],
            claims=[claim],
            supports=[self.support, self.second_support],
            assumptions=[assumption],
        )
        self.assertEqual(ledger.claims_without_sources(), [])
        self.assertEqual(ledger.unsupported_claims(), [])

    def test_duplicate_ids_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate source_id"):
            ClaimLedger(sources=[self.source, self.source])

    def test_missing_support_stays_visible_and_speculative(self):
        claim = ClaimRecord("CLM:UNSUPPORTED:v1", "unsupported interpretation")
        ledger = ClaimLedger(claims=[claim])
        self.assertEqual(claim.grade, EvidenceGrade.SPECULATIVE)
        self.assertEqual(ledger.claims_without_sources(), [claim.claim_id])

    def test_missing_or_speculative_support_cannot_promote_claim(self):
        promoted = ClaimRecord(
            "CLM:UNSUPPORTED:v1",
            "unsupported interpretation",
            EvidenceGrade.DEMONSTRATED,
            falsification_criteria="Reject if no direct observation exists.",
        )
        with self.assertRaisesRegex(ValueError, "cannot be promoted"):
            ClaimLedger(claims=[promoted])

        speculative_support = SupportRecord(
            "SUP:UNSUPPORTED:v1",
            promoted.claim_id,
            self.source.source_id,
            EvidenceModality.SPECULATION,
        )
        speculative_promoted = ClaimRecord(
            promoted.claim_id,
            promoted.statement,
            promoted.grade,
            support_ids=(speculative_support.support_id,),
            falsification_criteria=promoted.falsification_criteria,
        )
        with self.assertRaisesRegex(ValueError, "cannot be promoted"):
            ClaimLedger(
                sources=[self.source],
                claims=[speculative_promoted],
                supports=[speculative_support],
            )
        speculative_claim = ClaimRecord(
            promoted.claim_id,
            promoted.statement,
            support_ids=(speculative_support.support_id,),
        )
        ledger = ClaimLedger(
            sources=[self.source],
            claims=[speculative_claim],
            supports=[speculative_support],
        )
        self.assertEqual(ledger.unsupported_claims(), [speculative_claim.claim_id])

    def test_open_contradiction_cannot_be_hidden_by_promotion(self):
        claim = ClaimRecord(
            "CLM:WATER:REFERENCE:v1",
            "bounded reference claim",
            EvidenceGrade.DEMONSTRATED,
            support_ids=(self.support.support_id, self.second_support.support_id),
            contradiction_ids=("CTR:WATER:REFERENCE:v1",),
            falsification_criteria="Reject if the phase endpoint conflicts with observation.",
        )
        contradiction = ContradictionRecord(
            claim=claim.claim_id,
            conflicting_claim="CLM:WATER:CONFLICT:v1",
            contradiction_id="CTR:WATER:REFERENCE:v1",
            claim_ids=(claim.claim_id,),
            source_ids=(self.source.source_id,),
            dissent="The cited record does not settle the conflicting phase endpoint.",
        )
        with self.assertRaisesRegex(ValueError, "open contradiction"):
            ClaimLedger(
                sources=[self.source, self.second_source],
                claims=[claim],
                supports=[self.support, self.second_support],
                contradictions=[contradiction],
            )

        unlinked = ContradictionRecord(
            claim="same prose, no identifier",
            conflicting_claim="unlinked conflict",
            contradiction_id="CTR:UNLINKED:v1",
        )
        claim_without_forward_link = ClaimRecord(
            claim.claim_id,
            claim.statement,
            claim.grade,
            support_ids=claim.support_ids,
            falsification_criteria=claim.falsification_criteria,
        )
        with self.assertRaisesRegex(ValueError, "must link"):
            ClaimLedger(
                sources=[self.source, self.second_source],
                claims=[claim_without_forward_link],
                supports=[self.support, self.second_support],
                contradictions=[unlinked],
            )

    def test_open_contradiction_and_dissent_are_preserved_for_speculation(self):
        claim = ClaimRecord(
            "CLM:WATER:REFERENCE:v1",
            "bounded unresolved claim",
            contradiction_ids=("CTR:WATER:REFERENCE:v1",),
        )
        contradiction = ContradictionRecord(
            claim=claim.claim_id,
            conflicting_claim="alternative endpoint",
            contradiction_id="CTR:WATER:REFERENCE:v1",
            claim_ids=(claim.claim_id,),
            dissent="Alternative endpoint remains unresolved.",
        )
        summary = ClaimLedger(claims=[claim], contradictions=[contradiction]).verification_summary()
        self.assertEqual(summary["open_contradictions"], [contradiction.contradiction_id])
        self.assertEqual(summary["dissent"], [contradiction.dissent])

    def test_assumption_links_require_known_claims_and_sources(self):
        assumption = ResearchAssumption(
            "The source applies within the stated phase.",
            assumption_id="ASM:WATER:PHASE:v1",
            claim_ids=("CLM:WATER:REFERENCE:v1",),
            source_ids=(self.source.source_id,),
        )
        with self.assertRaisesRegex(ValueError, "unknown claim"):
            ClaimLedger(sources=[self.source], assumptions=[assumption])

    def test_persona_and_numeric_confidence_are_not_evidence_fields(self):
        with self.assertRaises(ValueError):
            SupportRecord(
                "SUP:PERSONA:v1",
                "CLM:PERSONA:v1",
                "SRC:PERSONA:v1",
                "persona",
            )
        with self.assertRaises(TypeError):
            ClaimRecord(  # type: ignore[call-arg]
                "CLM:CONFIDENCE:v1",
                "confidence is not support",
                confidence=0.99,
            )

    def test_legacy_record_gets_stable_ids_and_spelling_compatibility(self):
        first = EvidenceRecord(
            "bounded claim",
            "source citation",
            "calculation",
            EvidenceGrade.SPECULATIVE,
            independently_corrobated=False,
        )
        second = EvidenceRecord(
            "bounded claim",
            "source citation",
            "calculation",
            EvidenceGrade.SPECULATIVE,
            independently_corroborated=False,
        )
        self.assertEqual(first.claim_id, second.claim_id)
        self.assertEqual(first.source_id, second.source_id)
        self.assertEqual(first.support_id, second.support_id)
        self.assertFalse(first.independently_corroborated)
        self.assertFalse(second.independently_corrobated)

    def test_speculation_modality_cannot_be_relabelled_demonstrated(self):
        with self.assertRaisesRegex(ValueError, "cannot promote"):
            EvidenceRecord(
                "unsupported pathway",
                "agent assertion",
                EvidenceModality.SPECULATION,
                EvidenceGrade.DEMONSTRATED,
            )

    def test_support_assumption_and_contradiction_links_are_bidirectional(self):
        claim = ClaimRecord("CLM:LINKS:v1", "claim omits reverse links")
        support = SupportRecord(
            "SUP:LINKS:v1", claim.claim_id, self.source.source_id, "observation"
        )
        with self.assertRaisesRegex(ValueError, "does not link back from claim"):
            ClaimLedger(sources=[self.source], claims=[claim], supports=[support])

        assumption = ResearchAssumption(
            "material assumption",
            assumption_id="ASM:LINKS:v1",
            claim_ids=(claim.claim_id,),
        )
        with self.assertRaisesRegex(ValueError, "does not link back from claim"):
            ClaimLedger(claims=[claim], assumptions=[assumption])

        contradiction = ContradictionRecord(
            "claim", "counterclaim", contradiction_id="CTR:LINKS:v1",
            claim_ids=(claim.claim_id,),
        )
        with self.assertRaisesRegex(ValueError, "does not link back from claim"):
            ClaimLedger(claims=[claim], contradictions=[contradiction])

    def test_legacy_records_cannot_promote_or_claim_corroboration(self):
        for kwargs in (
            {"grade": EvidenceGrade.DEMONSTRATED},
            {"grade": EvidenceGrade.FRONTIER},
            {"grade": EvidenceGrade.SPECULATIVE, "independently_corroborated": True},
        ):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    EvidenceRecord("agent assertion", "agent citation", "report", **kwargs)

    def test_corroboration_is_derived_from_distinct_sources(self):
        one_support = SupportRecord(
            self.support.support_id,
            self.support.claim_id,
            self.support.source_id,
            self.support.modality,
            independently_corroborated=True,
        )
        one_claim = ClaimRecord(
            one_support.claim_id,
            "one source is not independent corroboration",
            support_ids=(one_support.support_id,),
        )
        with self.assertRaisesRegex(ValueError, "fewer than two distinct sources"):
            ClaimLedger(sources=[self.source], claims=[one_claim], supports=[one_support])

        claim = ClaimRecord(
            self.support.claim_id,
            "two independent observations",
            support_ids=(self.support.support_id, self.second_support.support_id),
        )
        ledger = ClaimLedger(
            sources=[self.source, self.second_source],
            claims=[claim],
            supports=[self.support, self.second_support],
        )
        self.assertEqual(ledger.verification_summary()["independently_corroborated"], 1)

    def test_grade_specific_promotion_and_falsification_are_enforced(self):
        with self.assertRaisesRegex(ValueError, "falsification_criteria"):
            ClaimRecord("CLM:NO:FALSIFICATION:v1", "unfalsifiable", EvidenceGrade.FRONTIER)

        model_supports = (
            SupportRecord(
                "SUP:MODEL:ONE:v1", "CLM:MODEL:v1", self.source.source_id,
                EvidenceModality.MODEL_INFERENCE,
            ),
            SupportRecord(
                "SUP:MODEL:TWO:v1", "CLM:MODEL:v1", self.second_source.source_id,
                EvidenceModality.MODEL_INFERENCE,
            ),
        )
        model_claim = ClaimRecord(
            "CLM:MODEL:v1", "modeled output", EvidenceGrade.DEMONSTRATED,
            support_ids=tuple(s.support_id for s in model_supports),
            falsification_criteria="Reject if direct observation disagrees.",
        )
        with self.assertRaisesRegex(ValueError, "model inference cannot become demonstrated"):
            ClaimLedger(
                sources=[self.source, self.second_source], claims=[model_claim],
                supports=model_supports,
            )

        calculation = SupportRecord(
            "SUP:ENGINEERING:CALC:v1", "CLM:ENGINEERING:v1",
            self.source.source_id, EvidenceModality.CALCULATION,
        )
        observation = SupportRecord(
            "SUP:ENGINEERING:OBS:v1", "CLM:ENGINEERING:v1",
            self.second_source.source_id, EvidenceModality.OBSERVATION,
        )
        engineering_claim = ClaimRecord(
            "CLM:ENGINEERING:v1", "bounded device requirement",
            EvidenceGrade.ENGINEERING_FEASIBLE,
            support_ids=(calculation.support_id, observation.support_id),
            falsification_criteria="Reject if measured performance misses the bounded requirement.",
        )
        ledger = ClaimLedger(
            sources=[self.source, self.second_source], claims=[engineering_claim],
            supports=[calculation, observation],
        )
        self.assertIn("demonstrated", ledger.verification_summary()["grade_promotion_criteria"])
        self.assertEqual(set(GRADE_PROMOTION_CRITERIA), set(EvidenceGrade))

    def test_resolved_contradiction_requires_rationale_and_resolution_sources(self):
        with self.assertRaisesRegex(ValueError, "resolution_rationale"):
            ContradictionRecord(
                "claim", "counterclaim", "RESOLVED", contradiction_id="CTR:RESOLVE:v1",
                claim_ids=("CLM:RESOLVE:v1",),
            )
        with self.assertRaisesRegex(ValueError, "resolution_source_ids"):
            ContradictionRecord(
                "claim", "counterclaim", "REJECTED", contradiction_id="CTR:RESOLVE:v1",
                claim_ids=("CLM:RESOLVE:v1",), resolution_rationale="bounded rationale",
            )

        contradiction = ContradictionRecord(
            "claim", "counterclaim", "RESOLVED", contradiction_id="CTR:RESOLVE:v1",
            claim_ids=("CLM:RESOLVE:v1",), dissent="Original dissent remains visible.",
            resolution_rationale="Independent observation falsified the counterclaim.",
            resolution_source_ids=(self.source.source_id,),
        )
        claim = ClaimRecord(
            "CLM:RESOLVE:v1", "resolved bounded claim",
            contradiction_ids=(contradiction.contradiction_id,),
        )
        ledger = ClaimLedger(
            sources=[self.source], claims=[claim], contradictions=[contradiction]
        )
        self.assertEqual(ledger.verification_summary()["dissent"], [contradiction.dissent])

    def test_ledger_is_immutable_after_validation(self):
        ledger = ClaimLedger(claims=[ClaimRecord("CLM:IMMUTABLE:v1", "bounded claim")])
        with self.assertRaises(AttributeError):
            ledger.claims.append(  # type: ignore[attr-defined]
                ClaimRecord(
                    "CLM:BYPASS:v1", "unsupported promoted claim",
                    EvidenceGrade.DEMONSTRATED,
                    falsification_criteria="Reject without observation.",
                )
            )
        with self.assertRaises(FrozenInstanceError):
            ledger.claims = ()  # type: ignore[misc]
        with self.assertRaisesRegex(TypeError, "immutable"):
            ledger.add(
                EvidenceRecord("legacy", "citation", "report", EvidenceGrade.SPECULATIVE)
            )


if __name__ == "__main__":
    unittest.main()
