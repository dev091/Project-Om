"""Repository/PNA receipt adapter for evidence-derived Brahma states."""

from __future__ import annotations

from hashlib import sha256
import json
import re

from .pna import PNAValidationReport, ReceiptStatus
from .schemas import EvidenceState, _linked_ids, _identifier


_HEX_40 = re.compile(r"(?!0{40})[0-9a-f]{40}")
_HEX_64 = re.compile(r"(?!0{64})[0-9a-f]{64}")


class EvidencePackageReceipt:
    """Immutable receipt whose constructor is reserved to the validator."""

    __slots__ = (
        "package_id",
        "package_sha256",
        "source_revision",
        "claim_ids",
        "source_ids",
        "assumption_ids",
        "contradiction_ids",
        "pna_benchmark_id",
        "pna_source_binding_ids",
        "derived_evidence_state",
        "receipt_sha256",
        "source_body_limit",
        "_sealed",
    )

    def __new__(cls, *args: object, **kwargs: object) -> "EvidencePackageReceipt":
        raise TypeError("EvidencePackageReceipt is validator-issued and cannot be constructed directly")

    def __setattr__(self, name: str, value: object) -> None:
        raise AttributeError("EvidencePackageReceipt is immutable")

    @classmethod
    def _issue(cls, **values: object) -> "EvidencePackageReceipt":
        receipt = object.__new__(cls)
        for name, value in values.items():
            object.__setattr__(receipt, name, value)
        object.__setattr__(receipt, "_sealed", True)
        return receipt

    def __repr__(self) -> str:
        return (
            "EvidencePackageReceipt("
            f"package_id={self.package_id!r}, receipt_sha256={self.receipt_sha256!r}, "
            f"derived_evidence_state={self.derived_evidence_state!r})"
        )


def validate_evidence_package(
    *,
    package_id: str,
    package_bytes: bytes,
    package_sha256: str,
    source_revision: str,
    pna_report: PNAValidationReport,
    claim_ids: tuple[str, ...],
    source_ids: tuple[str, ...],
    assumption_ids: tuple[str, ...],
    contradiction_ids: tuple[str, ...],
    source_body_limit: str = "EXTERNAL_RESPONSE_BYTES_NOT_AUTHENTICATED",
) -> EvidencePackageReceipt:
    """Authenticate package bytes and bind an already validator-issued PNA report.

    This adapter does not upgrade the PNA report.  In particular, unresolved
    isotope identity and unevaluated nuclide balance remain explicit, and the
    current contract can derive at most ``FRONTIER``.
    """

    package_id = _identifier(package_id, "PKG", "package_id")
    if not isinstance(package_bytes, bytes) or not package_bytes:
        raise ValueError("evidence package bytes must be nonempty immutable input")
    if not _HEX_64.fullmatch(package_sha256):
        raise ValueError("package_sha256 must be a nonzero SHA-256 digest")
    if sha256(package_bytes).hexdigest() != package_sha256:
        raise ValueError("evidence package bytes do not match package_sha256")
    if not _HEX_40.fullmatch(source_revision):
        raise ValueError("source_revision must be a nonzero exact Git commit SHA")
    if not isinstance(pna_report, PNAValidationReport):
        raise TypeError("pna_report must be validator-issued")
    required = (
        pna_report.element_balance,
        pna_report.charge_balance,
        pna_report.process_boundary,
        pna_report.provenance_binding,
    )
    if any(item.status is not ReceiptStatus.PASS for item in required):
        raise ValueError("PNA element, charge, process and provenance receipts must PASS")
    if (
        pna_report.isotope_identity.status is not ReceiptStatus.UNRESOLVED
        or pna_report.nuclide_balance.status is not ReceiptStatus.NOT_EVALUATED
        or pna_report.physical_execution
        or pna_report.derived_evidence_state is not EvidenceState.FRONTIER
    ):
        raise ValueError("PNA report exceeds or conflicts with the digital-only evidence boundary")
    claims = _linked_ids(claim_ids, "CLM", "claim_ids")
    sources = _linked_ids(source_ids, "SRC", "source_ids")
    assumptions = _linked_ids(assumption_ids, "ASM", "assumption_ids")
    contradictions = _linked_ids(contradiction_ids, "CTR", "contradiction_ids")
    if not all((claims, sources, assumptions, contradictions)):
        raise ValueError("evidence package must link claims, sources, assumptions, and contradictions")
    if not set(pna_report.source_binding_ids).issubset(sources):
        raise ValueError("evidence package omits a PNA-authenticated source identity")
    if source_body_limit != "EXTERNAL_RESPONSE_BYTES_NOT_AUTHENTICATED":
        raise ValueError("missing external source-body evidence must remain explicitly unverified")
    payload = {
        "package_id": package_id,
        "package_sha256": package_sha256,
        "source_revision": source_revision,
        "claim_ids": claims,
        "source_ids": sources,
        "assumption_ids": assumptions,
        "contradiction_ids": contradictions,
        "pna_benchmark_id": pna_report.benchmark_id,
        "pna_source_binding_ids": pna_report.source_binding_ids,
        "derived_evidence_state": EvidenceState.FRONTIER.value,
        "source_body_limit": source_body_limit,
    }
    receipt_sha = sha256(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    issued = dict(payload)
    issued["derived_evidence_state"] = EvidenceState.FRONTIER
    issued["receipt_sha256"] = receipt_sha
    return EvidencePackageReceipt._issue(**issued)
