"""Phase 1 R2 -- Council evidence layer wired into blueprint claims.

Covers the identifier grammar, the typed evidence records, the blueprint
adapter, and the BrahmaEngine wiring. Every validation rule asserted here was
mutation-tested: the rule was broken in turn and this suite was confirmed to
go red before the rule was restored.
"""

from dataclasses import dataclass, field
import datetime
import unittest

from src.brahma.core import BrahmaEngine
from src.brahma.evidence_adapter import (
    CitationStatus,
    audit_blueprint_evidence,
    cite,
    contested_claim_ids,
    evidence_backed_state,
    is_settled,
    state_overreach,
)
from src.brahma.schemas import (
    BrahmaResearchRequest,
    CandidatePathway,
    EvidenceState,
    ResearchAssumption,
)
from src.council import identifiers
from src.council.evidence import (
    ClaimLedger,
    ClaimRecord,
    EvidenceGrade,
    EvidenceIndex,
    EvidenceModality,
    EvidenceRecord,
    SourceAttestation,
    SourceRecord,
    SupportEdge,
)


HASH_A = "a" * 64
HASH_B = "b" * 64
YESTERDAY = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
TOMORROW = (datetime.date.today() + datetime.timedelta(days=1)).isoformat()


@dataclass(frozen=True)
class CitingRecord:
    """A record in the shape the R3 ledgers give assumptions and contradictions."""

    assumption_id: str = "ASM:TEST:RECORD:v1"
    claim_ids: tuple = ()
    source_ids: tuple = ()
    statement: str = "a statement"


@dataclass
class Blueprintish:
    assumptions: list = field(default_factory=list)
    contradictions: list = field(default_factory=list)
    pathways: list = field(default_factory=list)


def attested_source(source_id: str = "SRC:TEST:ATTESTED:v1") -> SourceRecord:
    return SourceRecord(
        source_id,
        "An attested source",
        attestation=SourceAttestation.RETRIEVAL_AUTHENTICATED,
        content_sha256=HASH_A,
        retrieved_at=YESTERDAY,
    )


# ---------------------------------------------------------------------------
# Identifier grammar
# ---------------------------------------------------------------------------


class IdentifierGrammarTests(unittest.TestCase):
    def test_well_formed_identifier_is_normalized(self):
        self.assertEqual(
            identifiers.parse_identifier("  SRC:WAT:PNA:PERIODIC:v1 ", "SRC"),
            "SRC:WAT:PNA:PERIODIC:v1",
        )

    def test_version_suffix_is_mandatory(self):
        with self.assertRaises(ValueError):
            identifiers.parse_identifier("SRC:WAT:PERIODIC", "SRC")

    def test_version_zero_and_leading_zero_are_rejected(self):
        for bad in ("SRC:WAT:v0", "SRC:WAT:v01"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                identifiers.parse_identifier(bad, "SRC")

    def test_bare_prefix_is_not_an_identity(self):
        with self.assertRaises(ValueError):
            identifiers.parse_identifier("SRC:v1", "SRC")

    def test_prefix_must_match_request(self):
        with self.assertRaises(ValueError):
            identifiers.parse_identifier("CLM:WAT:A:v1", "SRC")

    def test_unknown_prefix_is_rejected(self):
        with self.assertRaises(ValueError):
            identifiers.parse_identifier("XYZ:WAT:A:v1", "XYZ")

    def test_non_string_is_rejected(self):
        for bad in (None, 7, ["SRC:A:v1"]):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                identifiers.parse_identifier(bad, "SRC")

    def test_overlong_identifier_is_rejected(self):
        long_id = "SRC:" + ("A" * identifiers.MAX_ID_LENGTH) + ":v1"
        with self.assertRaises(ValueError):
            identifiers.parse_identifier(long_id, "SRC")

    def test_identifier_tuple_rejects_a_bare_string(self):
        # Pinned by message: without the guard a bare string is iterated into
        # characters and still raises, which would let this test pass while the
        # rule it exists for is gone.
        with self.assertRaisesRegex(ValueError, "not a bare string"):
            identifiers.identifier_tuple("SRC:WAT:A:v1", "SRC", "source_ids")

    def test_identifier_tuple_rejects_duplicates(self):
        with self.assertRaises(ValueError):
            identifiers.identifier_tuple(
                ["SRC:WAT:A:v1", "SRC:WAT:A:v1"], "SRC", "source_ids"
            )

    def test_derived_identifier_is_deterministic_and_marked(self):
        first = identifiers.derived_identifier("CLM", "alpha", "beta")
        second = identifiers.derived_identifier("CLM", "alpha", "beta")
        self.assertEqual(first, second)
        self.assertTrue(first.startswith("CLM:AUTO:"))
        self.assertTrue(first.endswith(":v1"))
        self.assertTrue(identifiers.is_derived(first, "CLM"))
        self.assertFalse(identifiers.is_derived("CLM:WAT:A:v1", "CLM"))
        # A derived identifier must itself be a valid identifier.
        identifiers.parse_identifier(first, "CLM")


AGREEMENT_CORPUS = (
    ("SRC:WAT:PNA:PERIODIC:v1", True),
    ("SRC:WAT:A.B_C-D:v12", True),
    ("SRC:WAT:PERIODIC", False),
    ("SRC:v1", False),
    ("SRC:WAT:v0", False),
    ("SRC:WAT:v01", False),
    ("SRC::WAT:v1", False),
    ("SRC:WAT:_LEAD:v1", False),
    ("SRC:WAT:TRAIL_:v1", False),
    ("src:wat:a:v1", False),
    ("", False),
)


class GrammarAgreementTests(unittest.TestCase):
    """The three copies of the grammar must accept and reject the same strings.

    R3 (`src/brahma/schemas.py`) and R5 (`src/brahma/resources.py`) each state
    the grammar themselves rather than importing it, so that no module shadows
    another. These tests pin the copies together; they skip on a checkout where
    the sibling branch has not landed yet.
    """

    def _agrees(self, validator):
        for value, expected in AGREEMENT_CORPUS:
            with self.subTest(value=value):
                if expected:
                    self.assertEqual(
                        validator(value, "SRC", "source_id"),
                        identifiers.parse_identifier(value, "SRC", "source_id"),
                    )
                else:
                    with self.assertRaises(ValueError):
                        identifiers.parse_identifier(value, "SRC", "source_id")
                    with self.assertRaises(ValueError):
                        validator(value, "SRC", "source_id")

    def test_agrees_with_r3_ledger_grammar(self):
        try:
            from src.brahma.schemas import parse_identifier as r3_parse
        except ImportError:  # pragma: no cover - R3 not merged here
            self.skipTest("R3 ledger identifiers not present on this revision")
        self._agrees(r3_parse)

    def test_agrees_with_r5_resource_grammar(self):
        try:
            from src.brahma.resources import (
                parse_resource_identifier as r5_parse,
            )
        except ImportError:  # pragma: no cover - R5 not merged here
            self.skipTest("R5 resource identifiers not present on this revision")
        self._agrees(r5_parse)


# ---------------------------------------------------------------------------
# SourceRecord: a label is not an authentication
# ---------------------------------------------------------------------------


class SourceAttestationTests(unittest.TestCase):
    def test_default_attestation_is_identifier_only(self):
        source = SourceRecord("SRC:WAT:A:v1", "A citation")
        self.assertIs(source.attestation, SourceAttestation.IDENTIFIER_ONLY)
        self.assertTrue(source.is_identifier_only)

    def test_identifier_only_source_may_not_carry_a_content_hash(self):
        with self.assertRaises(ValueError):
            SourceRecord("SRC:WAT:A:v1", "A citation", content_sha256=HASH_A)

    def test_identifier_only_source_may_not_carry_a_retrieval_date(self):
        with self.assertRaises(ValueError):
            SourceRecord("SRC:WAT:A:v1", "A citation", retrieved_at=YESTERDAY)

    def test_content_hash_attestation_requires_a_hash(self):
        with self.assertRaises(ValueError):
            SourceRecord(
                "SRC:WAT:A:v1",
                "A citation",
                attestation=SourceAttestation.CONTENT_HASH_RECORDED,
                retrieved_at=YESTERDAY,
            )

    def test_authenticated_attestation_requires_a_retrieval_date(self):
        with self.assertRaises(ValueError):
            SourceRecord(
                "SRC:WAT:A:v1",
                "A citation",
                attestation=SourceAttestation.RETRIEVAL_AUTHENTICATED,
                content_sha256=HASH_A,
            )

    def test_content_hash_must_be_lowercase_sha256(self):
        for bad in ("A" * 64, "a" * 63, "a" * 65, "g" * 64, 1234):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                SourceRecord(
                    "SRC:WAT:A:v1",
                    "A citation",
                    attestation=SourceAttestation.CONTENT_HASH_RECORDED,
                    content_sha256=bad,
                    retrieved_at=YESTERDAY,
                )

    def test_retrieval_date_must_be_canonical_and_not_future(self):
        for bad in (TOMORROW, "2026-1-2", "not-a-date"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                SourceRecord(
                    "SRC:WAT:A:v1",
                    "A citation",
                    attestation=SourceAttestation.CONTENT_HASH_RECORDED,
                    content_sha256=HASH_A,
                    retrieved_at=bad,
                )

    def test_citation_must_be_nonblank(self):
        with self.assertRaises(ValueError):
            SourceRecord("SRC:WAT:A:v1", "   ")

    def test_source_id_must_be_a_valid_identifier(self):
        with self.assertRaises(ValueError):
            SourceRecord("SRC:WAT:A", "A citation")

    def test_unknown_attestation_is_rejected(self):
        with self.assertRaises(ValueError):
            SourceRecord("SRC:WAT:A:v1", "A citation", attestation="very_sure")

    def test_index_separates_named_sources_from_attested_ones(self):
        index = EvidenceIndex(
            sources=[
                SourceRecord("SRC:WAT:LABEL:v1", "Only a name"),
                attested_source("SRC:WAT:REAL:v1"),
            ]
        )
        self.assertEqual(
            index.source_ids(), ("SRC:WAT:LABEL:v1", "SRC:WAT:REAL:v1")
        )
        self.assertEqual(index.authenticated_source_ids(), ("SRC:WAT:REAL:v1",))
        self.assertEqual(index.unattested_source_ids(), ("SRC:WAT:LABEL:v1",))


# ---------------------------------------------------------------------------
# Claims and grade promotion
# ---------------------------------------------------------------------------


class ClaimRecordTests(unittest.TestCase):
    def test_default_grade_is_speculative(self):
        claim = ClaimRecord("CLM:WAT:A:v1", "Water is a liquid at 300 K and 1 atm")
        self.assertIs(claim.grade, EvidenceGrade.SPECULATIVE)
        self.assertFalse(claim.is_promoted)

    def test_promoted_claim_requires_falsification_criteria(self):
        with self.assertRaises(ValueError):
            ClaimRecord("CLM:WAT:A:v1", "A statement", EvidenceGrade.FRONTIER)

    def test_statement_must_be_nonblank(self):
        with self.assertRaises(ValueError):
            ClaimRecord("CLM:WAT:A:v1", "  ")

    def test_unknown_grade_is_rejected(self):
        with self.assertRaises(ValueError):
            ClaimRecord("CLM:WAT:A:v1", "A statement", "very_likely")

    def test_statement_text_never_becomes_a_citation(self):
        """A statement that mentions an identifier still cites nothing."""
        claim = ClaimRecord(
            "CLM:WAT:A:v1",
            "Established by SRC:WAT:PNA:PERIODIC:v1 and CLM:WAT:OTHER:v1",
        )
        index = EvidenceIndex(claims=[claim])
        self.assertEqual(index.edges_for("CLM:WAT:A:v1"), ())
        self.assertEqual(index.source_ids(), ())
        self.assertEqual(index.unsupported_claim_ids(), ("CLM:WAT:A:v1",))


class IndexIntegrityTests(unittest.TestCase):
    def test_duplicate_source_id_is_rejected(self):
        with self.assertRaises(ValueError):
            EvidenceIndex(
                sources=[
                    SourceRecord("SRC:WAT:A:v1", "one"),
                    SourceRecord("SRC:WAT:A:v1", "two"),
                ]
            )

    def test_duplicate_claim_id_is_rejected(self):
        with self.assertRaises(ValueError):
            EvidenceIndex(
                claims=[
                    ClaimRecord("CLM:WAT:A:v1", "one"),
                    ClaimRecord("CLM:WAT:A:v1", "two"),
                ]
            )

    def test_duplicate_support_edge_is_rejected(self):
        with self.assertRaises(ValueError):
            EvidenceIndex(
                sources=[SourceRecord("SRC:WAT:A:v1", "one")],
                claims=[ClaimRecord("CLM:WAT:A:v1", "one")],
                edges=[
                    SupportEdge("CLM:WAT:A:v1", "SRC:WAT:A:v1"),
                    SupportEdge("CLM:WAT:A:v1", "SRC:WAT:A:v1"),
                ],
            )

    def test_edge_to_unknown_claim_is_rejected(self):
        with self.assertRaises(ValueError):
            EvidenceIndex(
                sources=[SourceRecord("SRC:WAT:A:v1", "one")],
                edges=[SupportEdge("CLM:WAT:MISSING:v1", "SRC:WAT:A:v1")],
            )

    def test_edge_to_unknown_source_is_rejected(self):
        with self.assertRaises(ValueError):
            EvidenceIndex(
                claims=[ClaimRecord("CLM:WAT:A:v1", "one")],
                edges=[SupportEdge("CLM:WAT:A:v1", "SRC:WAT:MISSING:v1")],
            )

    def test_index_rejects_foreign_record_types(self):
        with self.assertRaises(ValueError):
            EvidenceIndex(sources=[object()])


class GradePromotionTests(unittest.TestCase):
    def _index(self, grade, edges, sources=None, criteria="Falsified by X"):
        return EvidenceIndex(
            sources=sources
            or [
                attested_source("SRC:WAT:A:v1"),
                SourceRecord("SRC:WAT:B:v1", "second"),
            ],
            claims=[ClaimRecord("CLM:WAT:A:v1", "A statement", grade, criteria)],
            edges=edges,
        )

    def test_promoted_claim_with_no_support_is_rejected(self):
        with self.assertRaises(ValueError):
            self._index(EvidenceGrade.FRONTIER, [])

    def test_speculation_alone_cannot_support_a_promotion(self):
        with self.assertRaises(ValueError):
            self._index(
                EvidenceGrade.FRONTIER,
                [
                    SupportEdge(
                        "CLM:WAT:A:v1", "SRC:WAT:A:v1", EvidenceModality.SPECULATION
                    )
                ],
            )

    def test_frontier_accepts_a_single_substantive_support(self):
        index = self._index(
            EvidenceGrade.FRONTIER,
            [
                SupportEdge(
                    "CLM:WAT:A:v1", "SRC:WAT:B:v1", EvidenceModality.MODEL_INFERENCE
                )
            ],
        )
        self.assertEqual(index.unsupported_claim_ids(), ())

    def test_demonstrated_requires_direct_observation(self):
        with self.assertRaises(ValueError):
            self._index(
                EvidenceGrade.DEMONSTRATED,
                [
                    SupportEdge(
                        "CLM:WAT:A:v1",
                        "SRC:WAT:A:v1",
                        EvidenceModality.MODEL_INFERENCE,
                    ),
                    SupportEdge(
                        "CLM:WAT:A:v1",
                        "SRC:WAT:B:v1",
                        EvidenceModality.CALCULATION,
                    ),
                ],
            )

    def test_demonstrated_requires_two_distinct_sources(self):
        with self.assertRaises(ValueError):
            self._index(
                EvidenceGrade.DEMONSTRATED,
                [
                    SupportEdge(
                        "CLM:WAT:A:v1", "SRC:WAT:A:v1", EvidenceModality.OBSERVATION
                    ),
                    SupportEdge(
                        "CLM:WAT:A:v1", "SRC:WAT:A:v1", EvidenceModality.CALCULATION
                    ),
                ],
            )

    def test_demonstrated_cannot_rest_only_on_bare_identifiers(self):
        """Two well-formed SRC ids are two labels, not a demonstration."""
        with self.assertRaises(ValueError):
            self._index(
                EvidenceGrade.DEMONSTRATED,
                [
                    SupportEdge(
                        "CLM:WAT:A:v1", "SRC:WAT:A:v1", EvidenceModality.OBSERVATION
                    ),
                    SupportEdge(
                        "CLM:WAT:A:v1", "SRC:WAT:B:v1", EvidenceModality.OBSERVATION
                    ),
                ],
                sources=[
                    SourceRecord("SRC:WAT:A:v1", "label one"),
                    SourceRecord("SRC:WAT:B:v1", "label two"),
                ],
            )

    def test_demonstrated_claim_with_full_support_is_accepted(self):
        index = self._index(
            EvidenceGrade.DEMONSTRATED,
            [
                SupportEdge(
                    "CLM:WAT:A:v1", "SRC:WAT:A:v1", EvidenceModality.OBSERVATION
                ),
                SupportEdge(
                    "CLM:WAT:A:v1", "SRC:WAT:B:v1", EvidenceModality.OBSERVATION
                ),
            ],
        )
        self.assertEqual(
            index.evidence_summary()["promoted_claim_ids"], ("CLM:WAT:A:v1",)
        )

    def test_engineering_feasible_requires_observation_and_calculation(self):
        with self.assertRaises(ValueError):
            self._index(
                EvidenceGrade.ENGINEERING_FEASIBLE,
                [
                    SupportEdge(
                        "CLM:WAT:A:v1", "SRC:WAT:A:v1", EvidenceModality.OBSERVATION
                    ),
                    SupportEdge(
                        "CLM:WAT:A:v1", "SRC:WAT:B:v1", EvidenceModality.OBSERVATION
                    ),
                ],
            )

    def test_engineering_feasible_requires_two_distinct_sources(self):
        with self.assertRaises(ValueError):
            self._index(
                EvidenceGrade.ENGINEERING_FEASIBLE,
                [
                    SupportEdge(
                        "CLM:WAT:A:v1", "SRC:WAT:A:v1", EvidenceModality.OBSERVATION
                    ),
                    SupportEdge(
                        "CLM:WAT:A:v1", "SRC:WAT:A:v1", EvidenceModality.CALCULATION
                    ),
                ],
            )


# ---------------------------------------------------------------------------
# Adapter: citing, and being visibly unsourced
# ---------------------------------------------------------------------------


class CitationStatusTests(unittest.TestCase):
    def setUp(self):
        self.index = EvidenceIndex(
            sources=[
                SourceRecord("SRC:WAT:LABEL:v1", "Only a name"),
                attested_source("SRC:WAT:REAL:v1"),
            ],
            claims=[ClaimRecord("CLM:WAT:A:v1", "A statement")],
        )

    def test_record_without_citation_fields_is_unsourced(self):
        """The pre-R3 record shape declares nothing and must read as unsourced."""
        assumption = ResearchAssumption(statement="Scope holds", critical=True)
        citation = cite(assumption, self.index, kind="assumption")
        self.assertIs(citation.status, CitationStatus.UNSOURCED)
        self.assertFalse(citation.is_sourced)
        self.assertEqual(citation.declared_source_ids, ())

    def test_record_citing_a_present_source_is_sourced(self):
        citation = cite(
            CitingRecord(source_ids=("SRC:WAT:LABEL:v1",)),
            self.index,
            kind="assumption",
        )
        self.assertIs(citation.status, CitationStatus.SOURCED)
        self.assertEqual(citation.resolved_source_ids, ("SRC:WAT:LABEL:v1",))

    def test_sourced_is_not_attested(self):
        """A fully SOURCED record may have zero authenticated sources."""
        citation = cite(
            CitingRecord(source_ids=("SRC:WAT:LABEL:v1",)),
            self.index,
            kind="assumption",
        )
        self.assertIs(citation.status, CitationStatus.SOURCED)
        self.assertEqual(citation.attested_source_ids, ())
        attested = cite(
            CitingRecord(source_ids=("SRC:WAT:REAL:v1",)),
            self.index,
            kind="assumption",
        )
        self.assertEqual(attested.attested_source_ids, ("SRC:WAT:REAL:v1",))

    def test_missing_source_is_dangling_not_sourced(self):
        citation = cite(
            CitingRecord(source_ids=("SRC:WAT:GHOST:v1",)),
            self.index,
            kind="assumption",
        )
        self.assertIs(citation.status, CitationStatus.DANGLING)
        self.assertEqual(citation.missing_source_ids, ("SRC:WAT:GHOST:v1",))
        self.assertEqual(citation.resolved_source_ids, ())

    def test_missing_claim_is_dangling(self):
        citation = cite(
            CitingRecord(
                claim_ids=("CLM:WAT:GHOST:v1",), source_ids=("SRC:WAT:LABEL:v1",)
            ),
            self.index,
            kind="assumption",
        )
        self.assertIs(citation.status, CitationStatus.DANGLING)
        self.assertEqual(citation.missing_claim_ids, ("CLM:WAT:GHOST:v1",))

    def test_without_an_index_nothing_is_ever_sourced(self):
        unsourced = cite(CitingRecord(), None, kind="assumption")
        dangling = cite(
            CitingRecord(source_ids=("SRC:WAT:LABEL:v1",)), None, kind="assumption"
        )
        self.assertIs(unsourced.status, CitationStatus.UNSOURCED)
        self.assertIs(dangling.status, CitationStatus.DANGLING)

    def test_a_bare_string_is_not_a_citation(self):
        with self.assertRaisesRegex(ValueError, "not a bare string"):
            cite(CitingRecord(source_ids="SRC:WAT:LABEL:v1"), self.index, kind="a")

    def test_a_malformed_citation_raises_rather_than_resolving(self):
        with self.assertRaises(ValueError):
            cite(CitingRecord(source_ids=("SRC:WAT:LABEL",)), self.index, kind="a")

    def test_citations_are_validated_before_any_index_lookup(self):
        # With no index there is nothing to look a citation up against, so the
        # only thing that can reject a malformed one is the adapter's own
        # validation. This is what pins that validation in place.
        with self.assertRaises(ValueError):
            cite(CitingRecord(source_ids=("SRC:WAT:LABEL",)), None, kind="a")
        with self.assertRaisesRegex(ValueError, "not a bare string"):
            cite(CitingRecord(source_ids="SRC:WAT:LABEL:v1"), None, kind="a")
        with self.assertRaises(ValueError):
            cite(CitingRecord(claim_ids=("not-an-id",)), None, kind="a")

    def test_statement_text_is_never_read_as_a_citation(self):
        record = CitingRecord(
            statement="Confirmed by SRC:WAT:REAL:v1 and CLM:WAT:A:v1"
        )
        citation = cite(record, self.index, kind="assumption")
        self.assertIs(citation.status, CitationStatus.UNSOURCED)
        self.assertEqual(citation.declared_source_ids, ())
        self.assertEqual(citation.declared_claim_ids, ())

    def test_unregistered_record_is_not_given_a_parseable_identity(self):
        # A record type carrying no ledger identity at all. (The R3 ledgers
        # derive an ASM:AUTO:...:v1 identity for every ResearchAssumption, so
        # that type cannot exercise this path once R3 lands; the rule being
        # pinned is that the adapter never fabricates one for a record that
        # genuinely has none.)
        class Anonymous:
            statement = "No id"

        citation = cite(Anonymous(), None, kind="assumption")
        with self.assertRaises(ValueError):
            identifiers.parse_identifier(citation.record_identity, "ASM")

    def test_a_registered_record_keeps_its_own_identity_verbatim(self):
        citation = cite(CitingRecord("ASM:WAT:SCOPE:v1"), None, kind="assumption")
        self.assertEqual(citation.record_identity, "ASM:WAT:SCOPE:v1")


# ---------------------------------------------------------------------------
# Entitlement: what the citations actually support
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Contradictionish:
    contradiction_id: str = "CTR:TEST:A:v1"
    claim_ids: tuple = ()
    source_ids: tuple = ()
    resolution_status: str = "OPEN"


class EntitlementTests(unittest.TestCase):
    def setUp(self):
        self.index = EvidenceIndex(
            sources=[
                attested_source("SRC:WAT:A:v1"),
                SourceRecord("SRC:WAT:B:v1", "second"),
            ],
            claims=[
                ClaimRecord(
                    "CLM:WAT:STRONG:v1",
                    "Observed twice",
                    EvidenceGrade.DEMONSTRATED,
                    "Falsified by a contrary observation",
                ),
                ClaimRecord("CLM:WAT:WEAK:v1", "Untested"),
            ],
            edges=[
                SupportEdge(
                    "CLM:WAT:STRONG:v1", "SRC:WAT:A:v1", EvidenceModality.OBSERVATION
                ),
                SupportEdge(
                    "CLM:WAT:STRONG:v1", "SRC:WAT:B:v1", EvidenceModality.OBSERVATION
                ),
            ],
        )

    def test_uncited_record_is_entitled_to_nothing(self):
        self.assertIs(
            evidence_backed_state(CitingRecord(), self.index),
            EvidenceState.SPECULATIVE,
        )

    def test_without_an_index_nothing_is_entitled(self):
        record = CitingRecord(claim_ids=("CLM:WAT:STRONG:v1",))
        self.assertIs(
            evidence_backed_state(record, None), EvidenceState.SPECULATIVE
        )

    def test_dangling_citation_is_entitled_to_nothing(self):
        record = CitingRecord(claim_ids=("CLM:WAT:GHOST:v1",))
        self.assertIs(
            evidence_backed_state(record, self.index), EvidenceState.SPECULATIVE
        )

    def test_entitlement_follows_the_cited_claim(self):
        record = CitingRecord(claim_ids=("CLM:WAT:STRONG:v1",))
        self.assertIs(
            evidence_backed_state(record, self.index), EvidenceState.DEMONSTRATED
        )

    def test_entitlement_takes_the_most_conservative_cited_claim(self):
        record = CitingRecord(
            claim_ids=("CLM:WAT:STRONG:v1", "CLM:WAT:WEAK:v1")
        )
        self.assertIs(
            evidence_backed_state(record, self.index), EvidenceState.SPECULATIVE
        )

    def test_open_contradiction_removes_entitlement(self):
        record = CitingRecord(claim_ids=("CLM:WAT:STRONG:v1",))
        contested = contested_claim_ids(
            [Contradictionish(claim_ids=("CLM:WAT:STRONG:v1",))]
        )
        self.assertEqual(contested, ("CLM:WAT:STRONG:v1",))
        self.assertIs(
            evidence_backed_state(
                record, self.index, contested_claim_ids=contested
            ),
            EvidenceState.SPECULATIVE,
        )

    def test_resolved_contradiction_does_not_contest(self):
        contested = contested_claim_ids(
            [
                Contradictionish(
                    claim_ids=("CLM:WAT:STRONG:v1",), resolution_status="RESOLVED"
                )
            ]
        )
        self.assertEqual(contested, ())

    def test_unrecognized_resolution_status_still_contests(self):
        record = Contradictionish(
            claim_ids=("CLM:WAT:STRONG:v1",), resolution_status="PROBABLY_FINE"
        )
        self.assertFalse(is_settled(record))
        self.assertEqual(
            contested_claim_ids([record]), ("CLM:WAT:STRONG:v1",)
        )

    def test_non_string_resolution_status_is_rejected(self):
        with self.assertRaises(ValueError):
            contested_claim_ids([Contradictionish(resolution_status=1)])

    def test_overreaching_pathway_is_named(self):
        """Linkage is not entitlement, and this is where the two rules differ.

        `CandidatePathway.__post_init__` refuses a state above SPECULATIVE
        unless an assumption carries a source_id, so the original form of this
        case -- DEMONSTRATED with no assumptions at all -- can no longer be
        built. That rule stops an *unlinked* claim.

        It does not stop an *unsupported* one, which is what
        `state_overreach` is for. The pathway below satisfies linkage: it
        carries an assumption with a source_id. But `CandidatePathway` has no
        `claim_ids`/`source_ids` of its own, so it cites nothing the index can
        resolve, its entitlement is SPECULATIVE, and asserting DEMONSTRATED
        over that is still overreach. The two rules are complementary rather
        than redundant.
        """
        pathway = CandidatePathway(
            pathway_id="PW:1",
            name="linked but not entitled",
            description="",
            evidence_state=EvidenceState.DEMONSTRATED,
            assumptions=[
                ResearchAssumption(
                    statement="water is H2O",
                    rationale="periodic table",
                    source_ids=["SRC:WAT:PNA:PERIODIC:v1"],
                )
            ],
        )
        findings = state_overreach([pathway], self.index)
        self.assertEqual(
            findings,
            (("PW:1", EvidenceState.DEMONSTRATED, EvidenceState.SPECULATIVE),),
        )

    def test_a_pathway_within_its_entitlement_is_not_named(self):
        pathway = CandidatePathway(
            pathway_id="PW:1",
            name="honest",
            description="",
            evidence_state=EvidenceState.SPECULATIVE,
        )
        self.assertEqual(state_overreach([pathway], self.index), ())


# ---------------------------------------------------------------------------
# Blueprint audit and engine wiring
# ---------------------------------------------------------------------------


class BlueprintAuditTests(unittest.TestCase):
    def test_audit_separates_sourced_unsourced_and_dangling(self):
        index = EvidenceIndex(sources=[SourceRecord("SRC:WAT:A:v1", "one")])
        blueprint = Blueprintish(
            assumptions=[
                CitingRecord("ASM:TEST:S:v1", source_ids=("SRC:WAT:A:v1",)),
                CitingRecord("ASM:TEST:U:v1"),
                CitingRecord("ASM:TEST:D:v1", source_ids=("SRC:WAT:GHOST:v1",)),
            ]
        )
        report = audit_blueprint_evidence(blueprint, index)
        self.assertEqual(report.sourced_identities(), ("ASM:TEST:S:v1",))
        self.assertEqual(report.unsourced_identities(), ("ASM:TEST:U:v1",))
        self.assertEqual(report.dangling_identities(), ("ASM:TEST:D:v1",))
        self.assertTrue(report.index_attached)

    def test_every_unsourced_record_produces_a_missing_knowledge_entry(self):
        index = EvidenceIndex()
        blueprint = Blueprintish(
            assumptions=[CitingRecord("ASM:TEST:U1:v1"), CitingRecord("ASM:TEST:U2:v1")]
        )
        entries = audit_blueprint_evidence(blueprint, index).missing_knowledge_entries()
        self.assertEqual(len(entries), 2)
        self.assertTrue(all("unsourced" in entry for entry in entries))

    def test_audit_without_an_index_says_so(self):
        report = audit_blueprint_evidence(Blueprintish())
        self.assertFalse(report.index_attached)
        self.assertIn(
            "no Council evidence index attached",
            report.missing_knowledge_entries()[0],
        )


class EngineWiringTests(unittest.TestCase):
    def setUp(self):
        self.request = BrahmaResearchRequest(
            intent="Research a safe target", target_name="water"
        )

    def test_engine_reports_its_unsourced_assumptions(self):
        blueprint = BrahmaEngine(code_revision="test-rev").plan(self.request)
        self.assertTrue(
            any(
                "unsourced assumption" in entry
                for entry in blueprint.missing_knowledge
            ),
            blueprint.missing_knowledge,
        )

    def test_engine_default_contract_is_unchanged(self):
        blueprint = BrahmaEngine(code_revision="test-rev").plan(self.request)
        self.assertIs(blueprint.evidence_state, EvidenceState.SPECULATIVE)
        self.assertEqual(blueprint.pathways, [])
        self.assertTrue(any(a.critical for a in blueprint.assumptions))

    def test_attaching_an_index_is_visible_in_provenance(self):
        index = EvidenceIndex(sources=[SourceRecord("SRC:WAT:A:v1", "one")])
        without = BrahmaEngine(code_revision="r").plan(self.request)
        with_index = BrahmaEngine(code_revision="r", evidence_index=index).plan(
            self.request
        )
        self.assertNotEqual(
            without.provenance_fingerprint, with_index.provenance_fingerprint
        )

    def test_provenance_is_stable_with_an_index_attached(self):
        index = EvidenceIndex(sources=[SourceRecord("SRC:WAT:A:v1", "one")])
        engine = BrahmaEngine(code_revision="r", evidence_index=index)
        self.assertEqual(
            engine.plan(self.request).provenance_fingerprint,
            engine.plan(self.request).provenance_fingerprint,
        )

    def test_engine_audit_is_reachable_directly(self):
        engine = BrahmaEngine(code_revision="r")
        report = engine.audit_evidence(
            assumptions=engine.initial_assumptions(self.request),
            contradictions=[],
            pathways=[],
        )
        self.assertEqual(len(report.citations), 1)
        self.assertIs(report.citations[0].status, CitationStatus.UNSOURCED)


class LegacyLedgerTests(unittest.TestCase):
    """The original free-text ledger keeps working for any existing caller."""

    def test_legacy_ledger_contract_is_preserved(self):
        ledger = ClaimLedger()
        ledger.add(
            EvidenceRecord(
                claim="a claim", source="", source_type="report",
                grade=EvidenceGrade.SPECULATIVE,
            )
        )
        summary = ledger.verification_summary()
        self.assertEqual(summary["missing_sources"], ["a claim"])
        self.assertEqual(summary["total_claim_records"], 1)
        self.assertEqual(summary["frontier_or_speculative_count"], 1)
        self.assertEqual(summary["corroboration_fraction"], 0.0)


if __name__ == "__main__":
    unittest.main()
