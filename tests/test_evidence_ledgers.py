"""Contract tests for the Phase 1 assumption/contradiction evidence ledgers (R3).

Simulation-only bookkeeping. These tests assert that records carry stable,
structurally validated identities and declare their source links; they assert
nothing about scientific validity.
"""

import unittest

from src.brahma.core import BrahmaEngine
from src.brahma.feasibility import classify_blueprint
from src.brahma.schemas import (
    BrahmaResearchRequest,
    ContradictionRecord,
    ContradictionStatus,
    EvidenceLedger,
    EvidenceState,
    ResearchAssumption,
    ResearchUncertainty,
    parse_identifier,
)


VALID_ASM = "ASM:WAT:EXISTING_FEEDSTOCK:v1"
VALID_CTR = "CTR:WAT:SOURCE_BODY:v1"
VALID_CLM = "CLM:WAT:ANALYTICAL:v1"
VALID_SRC = "SRC:WAT:PNA:PERIODIC:v1"
OTHER_SRC = "SRC:WAT:PNA:ISOTOPE:v1"


class IdentifierGrammarTests(unittest.TestCase):
    def test_live_identifiers_are_accepted(self):
        self.assertEqual(parse_identifier(VALID_ASM, "ASM"), VALID_ASM)
        self.assertEqual(parse_identifier(VALID_CTR, "CTR"), VALID_CTR)
        self.assertEqual(parse_identifier(VALID_CLM, "CLM"), VALID_CLM)
        self.assertEqual(parse_identifier(VALID_SRC, "SRC"), VALID_SRC)

    def test_minimal_and_punctuated_forms_are_accepted(self):
        for value in ("ASM:WAT:v1", "ASM:WAT-2:sub.part:v12", "ASM:a1:v3"):
            with self.subTest(value=value):
                self.assertEqual(parse_identifier(value, "ASM"), value)

    def test_surrounding_whitespace_is_normalized(self):
        self.assertEqual(parse_identifier(f"  {VALID_ASM}\n", "ASM"), VALID_ASM)

    def test_structurally_invalid_identifiers_are_rejected(self):
        bad = [
            "",
            "   ",
            "ASM",
            "ASM:",
            "ASM:v1",                      # no namespace segment
            "ASM:WAT:EXISTING_FEEDSTOCK",  # no version suffix
            "ASM:WAT:v0",                  # version must be >= 1
            "ASM:WAT:v01",                 # no leading zero
            "ASM:WAT:V1",                  # version marker is lowercase v
            "ASM:WAT:vX",
            "ASM:WAT:1",
            "asm:WAT:v1",                  # prefix must be uppercase
            "ASMX:WAT:v1",                 # prefix is exactly three letters
            "AS:WAT:v1",
            "ASM::WAT:v1",                 # empty segment
            "ASM:WAT :v1",                 # no whitespace inside
            "ASM:-WAT:v1",                 # segment must start alphanumeric
            "ASM:WAT-:v1",                 # segment must end alphanumeric
            "ASM:WA/T:v1",
            "ASM:WAT:v1:",
        ]
        for value in bad:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    parse_identifier(value, "ASM")

    def test_non_string_identifier_is_rejected(self):
        for value in (None, 1, b"ASM:WAT:v1", ["ASM:WAT:v1"]):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    parse_identifier(value, "ASM")

    def test_overlong_identifier_is_rejected(self):
        value = "ASM:" + ("A" * 300) + ":v1"
        with self.assertRaises(ValueError):
            parse_identifier(value, "ASM")

    def test_prefix_must_match_the_requested_record_kind(self):
        with self.assertRaises(ValueError):
            parse_identifier(VALID_CTR, "ASM")
        with self.assertRaises(ValueError):
            parse_identifier(VALID_SRC, "CLM")

    def test_unregistered_prefix_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_identifier("XYZ:WAT:v1", "XYZ")


class ResearchAssumptionLedgerTests(unittest.TestCase):
    def test_curated_record_keeps_its_identity_and_links(self):
        record = ResearchAssumption(
            statement="Feedstock already exists in the reference body",
            rationale="declared in the source manifest",
            critical=True,
            assumption_id=VALID_ASM,
            claim_ids=[VALID_CLM],
            source_ids=[VALID_SRC, OTHER_SRC],
        )
        self.assertEqual(record.assumption_id, VALID_ASM)
        self.assertEqual(record.claim_ids, (VALID_CLM,))
        self.assertEqual(record.source_ids, (VALID_SRC, OTHER_SRC))
        self.assertTrue(record.is_sourced)
        self.assertTrue(record.has_curated_id)
        self.assertEqual(hash(record), hash(record))

    def test_absent_identity_is_derived_deterministically_into_auto_namespace(self):
        first = ResearchAssumption(statement="A", rationale="B", critical=True)
        second = ResearchAssumption(statement="A", rationale="B", critical=True)
        third = ResearchAssumption(statement="A", rationale="C", critical=True)
        self.assertEqual(first.assumption_id, second.assumption_id)
        self.assertNotEqual(first.assumption_id, third.assumption_id)
        self.assertTrue(first.assumption_id.startswith("ASM:AUTO:"))
        self.assertEqual(parse_identifier(first.assumption_id, "ASM"), first.assumption_id)

    def test_derived_identity_is_not_reported_as_curated(self):
        record = ResearchAssumption(statement="A")
        self.assertFalse(record.has_curated_id)

    def test_unsourced_assumption_is_never_reported_as_sourced(self):
        record = ResearchAssumption(statement="A", assumption_id=VALID_ASM)
        self.assertEqual(record.source_ids, ())
        self.assertFalse(record.is_sourced)

    def test_wrong_prefix_on_each_link_field_is_rejected(self):
        with self.assertRaises(ValueError):
            ResearchAssumption(statement="A", assumption_id=VALID_CTR)
        with self.assertRaises(ValueError):
            ResearchAssumption(statement="A", claim_ids=[VALID_SRC])
        with self.assertRaises(ValueError):
            ResearchAssumption(statement="A", source_ids=[VALID_CLM])

    def test_duplicate_source_links_are_rejected(self):
        with self.assertRaises(ValueError):
            ResearchAssumption(statement="A", source_ids=[VALID_SRC, VALID_SRC])

    def test_bare_string_is_not_silently_iterated_into_links(self):
        # A bare string is a sequence of characters; without an explicit guard
        # an empty one degrades silently to "no sources declared".
        with self.assertRaises(ValueError) as ctx:
            ResearchAssumption(statement="A", source_ids="")
        self.assertIn("not a bare string", str(ctx.exception))
        with self.assertRaises(ValueError) as ctx:
            ResearchAssumption(statement="A", source_ids=VALID_SRC)
        self.assertIn("not a bare string", str(ctx.exception))
        with self.assertRaises(ValueError):
            ResearchAssumption(statement="A", claim_ids=b"")

    def test_blank_statement_and_non_boolean_critical_are_rejected(self):
        with self.assertRaises(ValueError):
            ResearchAssumption(statement="   ")
        with self.assertRaises(ValueError):
            ResearchAssumption(statement="A", critical="yes")


class ContradictionLedgerTests(unittest.TestCase):
    def _resolved(self, **overrides):
        kwargs = dict(
            claim="body reports 3 sources",
            conflicting_claim="manifest reports 2 sources",
            resolution_status=ContradictionStatus.RESOLVED,
            contradiction_id=VALID_CTR,
            claim_ids=[VALID_CLM],
            source_ids=[VALID_SRC],
            resolution_rationale="third source was a duplicate transcription",
            resolution_source_ids=[OTHER_SRC],
        )
        kwargs.update(overrides)
        return ContradictionRecord(**kwargs)

    def test_open_record_is_valid_and_reports_open(self):
        record = ContradictionRecord(
            claim="a", conflicting_claim="b", contradiction_id=VALID_CTR
        )
        self.assertIs(record.resolution_status, ContradictionStatus.OPEN)
        self.assertEqual(record.resolution_status, "OPEN")
        self.assertTrue(record.is_open)
        self.assertFalse(record.is_sourced)

    def test_resolved_record_with_resolution_sources_is_valid(self):
        record = self._resolved()
        self.assertIs(record.resolution_status, ContradictionStatus.RESOLVED)
        self.assertFalse(record.is_open)
        self.assertEqual(record.resolution_source_ids, (OTHER_SRC,))
        self.assertTrue(record.is_sourced)

    def test_resolved_without_resolution_sources_is_rejected(self):
        with self.assertRaises(ValueError):
            self._resolved(resolution_source_ids=())

    def test_resolved_without_rationale_is_rejected(self):
        with self.assertRaises(ValueError):
            self._resolved(resolution_rationale="   ")

    def test_rejected_status_carries_the_same_burden(self):
        with self.assertRaises(ValueError):
            self._resolved(
                resolution_status=ContradictionStatus.REJECTED, resolution_source_ids=()
            )
        record = self._resolved(resolution_status="REJECTED")
        self.assertIs(record.resolution_status, ContradictionStatus.REJECTED)

    def test_open_record_may_not_carry_resolution_evidence(self):
        with self.assertRaises(ValueError):
            ContradictionRecord(
                claim="a",
                conflicting_claim="b",
                resolution_status=ContradictionStatus.OPEN,
                resolution_source_ids=[VALID_SRC],
                resolution_rationale="settled",
            )
        with self.assertRaises(ValueError):
            ContradictionRecord(
                claim="a",
                conflicting_claim="b",
                resolution_rationale="settled",
            )

    def test_resolution_sources_must_be_source_identifiers(self):
        with self.assertRaises(ValueError):
            self._resolved(resolution_source_ids=[VALID_CLM])
        with self.assertRaises(ValueError):
            self._resolved(resolution_source_ids=["SRC:WAT:PNA:ISOTOPE"])
        with self.assertRaises(ValueError):
            self._resolved(resolution_source_ids=[OTHER_SRC, OTHER_SRC])

    def test_unknown_status_is_rejected(self):
        for status in ("CLOSED", "resolved", "", None, 1):
            with self.subTest(status=status):
                with self.assertRaises(ValueError):
                    ContradictionRecord(
                        claim="a", conflicting_claim="b", resolution_status=status
                    )

    def test_absent_identity_is_derived_into_auto_namespace(self):
        record = ContradictionRecord(claim="a", conflicting_claim="b")
        self.assertTrue(record.contradiction_id.startswith("CTR:AUTO:"))
        self.assertFalse(record.has_curated_id)
        self.assertEqual(
            record.contradiction_id,
            ContradictionRecord(claim="a", conflicting_claim="b").contradiction_id,
        )

    def test_blank_claims_are_rejected(self):
        with self.assertRaises(ValueError):
            ContradictionRecord(claim=" ", conflicting_claim="b")
        with self.assertRaises(ValueError):
            ContradictionRecord(claim="a", conflicting_claim="")


class EvidenceLedgerTests(unittest.TestCase):
    def setUp(self):
        self.sourced = ResearchAssumption(
            statement="sourced", assumption_id=VALID_ASM, source_ids=[VALID_SRC]
        )
        self.unsourced = ResearchAssumption(
            statement="unsourced", assumption_id="ASM:SCOPE:SAFE:v1"
        )
        self.open_ctr = ContradictionRecord(
            claim="a", conflicting_claim="b", contradiction_id=VALID_CTR
        )

    def test_lookup_by_identifier(self):
        ledger = EvidenceLedger((self.sourced, self.unsourced), (self.open_ctr,))
        self.assertIs(ledger.assumption(VALID_ASM), self.sourced)
        self.assertIs(ledger.contradiction(VALID_CTR), self.open_ctr)
        with self.assertRaises(KeyError):
            ledger.assumption("ASM:MISSING:v1")

    def test_lookup_rejects_malformed_identifier(self):
        ledger = EvidenceLedger((self.sourced,), ())
        with self.assertRaises(ValueError):
            ledger.assumption("ASM:WAT")

    def test_duplicate_identities_are_rejected(self):
        twin = ResearchAssumption(statement="other", assumption_id=VALID_ASM)
        with self.assertRaises(ValueError):
            EvidenceLedger((self.sourced, twin), ())
        with self.assertRaises(ValueError):
            EvidenceLedger((), (self.open_ctr, self.open_ctr))

    def test_unsourced_records_are_reported_explicitly(self):
        ledger = EvidenceLedger((self.sourced, self.unsourced), (self.open_ctr,))
        self.assertEqual(ledger.unsourced_assumption_ids(), ("ASM:SCOPE:SAFE:v1",))
        self.assertEqual(ledger.unsourced_contradiction_ids(), (VALID_CTR,))
        self.assertEqual(ledger.open_contradiction_ids(), (VALID_CTR,))

    def test_cited_sources_span_records_and_resolutions(self):
        resolved = ContradictionRecord(
            claim="a",
            conflicting_claim="b",
            contradiction_id="CTR:WAT:OTHER:v1",
            resolution_status="RESOLVED",
            resolution_rationale="why",
            resolution_source_ids=[OTHER_SRC],
        )
        ledger = EvidenceLedger((self.sourced,), (resolved,))
        self.assertEqual(ledger.cited_source_ids(), tuple(sorted({VALID_SRC, OTHER_SRC})))

    def test_foreign_record_types_are_rejected(self):
        with self.assertRaises(ValueError):
            EvidenceLedger((ResearchUncertainty(item="x", source="y"),), ())
        with self.assertRaises(ValueError):
            EvidenceLedger((), (self.sourced,))


class BlueprintLedgerIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.request = BrahmaResearchRequest(
            intent="Research a safe target",
            target_name="water",
            required_properties={"phase": "liquid"},
        )
        self.blueprint = BrahmaEngine(code_revision="test-rev").plan(self.request)

    def test_engine_assumptions_carry_curated_stable_ids(self):
        ledger = self.blueprint.evidence_ledger
        self.assertEqual(
            [a.assumption_id for a in ledger.assumptions],
            ["ASM:SCOPE:SAFE_LEGAL_NONWEAPON_NONHUMAN:v1"],
        )
        self.assertTrue(all(a.has_curated_id for a in ledger.assumptions))

    def test_scope_assumption_is_reported_unsourced_not_silently_sourced(self):
        ledger = self.blueprint.evidence_ledger
        self.assertEqual(
            ledger.unsourced_assumption_ids(),
            ("ASM:SCOPE:SAFE_LEGAL_NONWEAPON_NONHUMAN:v1",),
        )
        self.assertEqual(ledger.cited_source_ids(), ())

    def test_ledger_ids_are_stable_across_identical_plans(self):
        again = BrahmaEngine(code_revision="test-rev").plan(self.request)
        self.assertEqual(
            [a.assumption_id for a in again.evidence_ledger.assumptions],
            [a.assumption_id for a in self.blueprint.evidence_ledger.assumptions],
        )

    def test_conservative_defaults_are_unchanged(self):
        self.assertEqual(self.blueprint.evidence_state, EvidenceState.SPECULATIVE)
        self.assertEqual(classify_blueprint([]), EvidenceState.SPECULATIVE)


if __name__ == "__main__":
    unittest.main()


class BareStringDegradationTests(unittest.TestCase):
    """A bare string must not silently become "no records" (R3 F4).

    `tuple("")` is `()`, so `EvidenceLedger("", ())` constructed an empty
    ledger from what was almost certainly a mistake at the call site. An
    empty ledger reads as "nothing was assumed", which is a claim, not an
    absence -- the same confusion `unsourced_assumption_ids()` exists to
    prevent. A non-empty string was already caught, but only incidentally:
    `tuple("abc")` yields characters, which fail the isinstance check for a
    reason unrelated to the real error.
    """

    def test_an_empty_string_is_refused_rather_than_read_as_no_records(self):
        with self.assertRaises(ValueError) as caught:
            EvidenceLedger("", ())
        self.assertIn("not a bare string", str(caught.exception))

    def test_an_empty_string_is_refused_for_contradictions_too(self):
        with self.assertRaises(ValueError) as caught:
            EvidenceLedger((), "")
        self.assertIn("not a bare string", str(caught.exception))

    def test_a_non_empty_string_fails_for_the_right_reason(self):
        for field in (("ASM:X:v1", ()), ((), "CTR:X:v1")):
            with self.subTest(field=field):
                with self.assertRaises(ValueError) as caught:
                    EvidenceLedger(*field)
                self.assertIn("not a bare string", str(caught.exception))

    def test_bytes_are_refused(self):
        with self.assertRaises(ValueError):
            EvidenceLedger(b"", ())

    def test_an_empty_ledger_is_still_constructible_when_meant(self):
        """Explicitly empty stays legal; only the bare string is refused."""
        ledger = EvidenceLedger((), ())
        self.assertEqual(ledger.assumptions, ())
        self.assertEqual(ledger.contradictions, ())
