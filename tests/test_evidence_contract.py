"""Adversarial tests for the Phase 1 claim/evidence contract."""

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


class EvidenceContractTests(unittest.TestCase):
    def setUp(self):
        self.source = SourceRecord("SRC:NIST:REFERENCE:v1", "NIST reference record")
        self.support = SupportRecord(
            "SUP:WATER:REFERENCE:v1",
            "CLM:WATER:REFERENCE:v1",
            self.source.source_id,
            EvidenceModality.SOURCE_REPORT,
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
        for identifier in ("", " ", "unknown", "SRC:", "CLM:wrong prefix"):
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
            support_ids=(self.support.support_id,),
            assumption_ids=(assumption.assumption_id,),
        )
        ledger = ClaimLedger(
            sources=[self.source],
            claims=[claim],
            supports=[self.support],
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
        )
        with self.assertRaisesRegex(ValueError, "cannot be promoted"):
            ClaimLedger(claims=[promoted])

        speculative_support = SupportRecord(
            "SUP:UNSUPPORTED:v1",
            promoted.claim_id,
            self.source.source_id,
            EvidenceModality.SPECULATION,
        )
        with self.assertRaisesRegex(ValueError, "cannot be promoted"):
            ClaimLedger(
                sources=[self.source],
                claims=[promoted],
                supports=[speculative_support],
            )
        speculative_claim = ClaimRecord(promoted.claim_id, promoted.statement)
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
            support_ids=(self.support.support_id,),
            contradiction_ids=("CTR:WATER:REFERENCE:v1",),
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
                sources=[self.source],
                claims=[claim],
                supports=[self.support],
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
        )
        with self.assertRaisesRegex(ValueError, "must link"):
            ClaimLedger(
                sources=[self.source],
                claims=[claim_without_forward_link],
                supports=[self.support],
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
            EvidenceGrade.FRONTIER,
            independently_corrobated=True,
        )
        second = EvidenceRecord(
            "bounded claim",
            "source citation",
            "calculation",
            EvidenceGrade.FRONTIER,
            independently_corroborated=True,
        )
        self.assertEqual(first.claim_id, second.claim_id)
        self.assertEqual(first.source_id, second.source_id)
        self.assertEqual(first.support_id, second.support_id)
        self.assertTrue(first.independently_corroborated)
        self.assertTrue(second.independently_corrobated)

    def test_speculation_modality_cannot_be_relabelled_demonstrated(self):
        with self.assertRaisesRegex(ValueError, "cannot promote"):
            EvidenceRecord(
                "unsupported pathway",
                "agent assertion",
                EvidenceModality.SPECULATION,
                EvidenceGrade.DEMONSTRATED,
            )


if __name__ == "__main__":
    unittest.main()
