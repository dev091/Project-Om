"""Typed digital-only resource accounting for Brahma blueprints.

The ledger preserves unknowns as unknowns.  It is neither a process design nor
an estimate of practical yield, device efficiency, or physical controllability.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import Enum
import re


_ID = re.compile(r"^[A-Z][A-Z0-9_]*:[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?(?::[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?)*$")
_DIGEST = re.compile(r"(?!0{64})[0-9a-f]{64}")


def _text(value: str, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be nonblank")
    return value.strip()


class QuantityStatus(str, Enum):
    KNOWN = "KNOWN"
    UNKNOWN = "UNKNOWN"


class QuantityLabel(str, Enum):
    SOURCE_TRANSCRIPTION = "SOURCE_TRANSCRIPTION"
    UNVERIFIED_SOURCE_VALUE = "UNVERIFIED_SOURCE_VALUE"
    MODEL_OUTPUT = "MODEL_OUTPUT"
    MEASUREMENT = "MEASUREMENT"
    SPECULATION = "SPECULATION"


class QuantityKind(str, Enum):
    FEEDSTOCK_H2 = "FEEDSTOCK_H2"
    FEEDSTOCK_O2 = "FEEDSTOCK_O2"
    INPUT_MASS = "INPUT_MASS"
    PRODUCT_MASS = "PRODUCT_MASS"
    ROUNDING_RESIDUAL = "ROUNDING_RESIDUAL"
    REACTION_ENTHALPY = "REACTION_ENTHALPY"
    HEAT_TO_SURROUNDINGS = "HEAT_TO_SURROUNDINGS"
    SOURCE_UNCERTAINTY = "SOURCE_UNCERTAINTY"
    MINIMUM_ELECTRICITY = "MINIMUM_ELECTRICITY"
    UPSTREAM_ENERGY = "UPSTREAM_ENERGY"


@dataclass(frozen=True)
class SystemBoundary:
    boundary_id: str
    description: str
    included: tuple[str, ...]
    excluded: tuple[str, ...]
    physical_device_present: bool = False

    def __post_init__(self) -> None:
        if not _ID.fullmatch(self.boundary_id) or not self.boundary_id.startswith("BOUNDARY:"):
            raise ValueError("boundary_id must be a stable BOUNDARY:... identifier")
        object.__setattr__(self, "description", _text(self.description, "description"))
        object.__setattr__(self, "included", tuple(_text(v, "included item") for v in self.included))
        object.__setattr__(self, "excluded", tuple(_text(v, "excluded item") for v in self.excluded))
        if not self.included or not self.excluded:
            raise ValueError("boundary must state both included and excluded terms")
        if not isinstance(self.physical_device_present, bool) or self.physical_device_present:
            raise ValueError("Phase 1 safe-water boundary is digital-only")


@dataclass(frozen=True)
class ResourceQuantity:
    quantity_id: str
    kind: QuantityKind | str
    status: QuantityStatus | str
    value: Decimal | None
    unit: str
    boundary_id: str
    label: QuantityLabel | str
    uncertainty: str
    falsifier: str
    source_ids: tuple[str, ...] = ()
    authorized_source_ids: tuple[str, ...] = ()
    evidence_receipt_sha256: str | None = None
    measurement_run_receipt_sha256: str | None = None
    source_body_authenticated: bool = False

    def __post_init__(self) -> None:
        if not _ID.fullmatch(self.quantity_id) or not self.quantity_id.startswith("QTY:"):
            raise ValueError("quantity_id must be a stable QTY:... identifier")
        try:
            kind = self.kind if isinstance(self.kind, QuantityKind) else QuantityKind(self.kind)
            status = self.status if isinstance(self.status, QuantityStatus) else QuantityStatus(self.status)
            label = self.label if isinstance(self.label, QuantityLabel) else QuantityLabel(self.label)
        except (TypeError, ValueError) as exc:
            raise ValueError("quantity kind, status, and label must be typed") from exc
        object.__setattr__(self, "kind", kind)
        object.__setattr__(self, "status", status)
        object.__setattr__(self, "label", label)
        object.__setattr__(self, "unit", _text(self.unit, "unit"))
        object.__setattr__(self, "uncertainty", _text(self.uncertainty, "uncertainty"))
        object.__setattr__(self, "falsifier", _text(self.falsifier, "falsifier"))
        if not _ID.fullmatch(self.boundary_id) or not self.boundary_id.startswith("BOUNDARY:"):
            raise ValueError("boundary_id must be a stable BOUNDARY:... identifier")
        source_ids = tuple(self.source_ids)
        authorized = tuple(self.authorized_source_ids)
        if any(not _ID.fullmatch(v) or not v.startswith("SRC:") for v in source_ids):
            raise ValueError("source_ids must contain stable SRC:... identifiers")
        if len(source_ids) != len(set(source_ids)):
            raise ValueError("source_ids contains duplicates")
        object.__setattr__(self, "source_ids", source_ids)
        if not authorized or any(not _ID.fullmatch(v) or not v.startswith("SRC:") for v in authorized):
            raise ValueError("authorized_source_ids must be repository-receipt source identities")
        if len(authorized) != len(set(authorized)) or not set(source_ids).issubset(authorized):
            raise ValueError("quantity source IDs are not authorized by the evidence receipt")
        object.__setattr__(self, "authorized_source_ids", authorized)
        if self.evidence_receipt_sha256 is None or not _DIGEST.fullmatch(
            self.evidence_receipt_sha256
        ):
            raise ValueError("quantity requires a nonzero evidence receipt digest")
        if status is QuantityStatus.UNKNOWN:
            if self.value is not None:
                raise ValueError("UNKNOWN quantity cannot coerce null to zero or another value")
            if label is not QuantityLabel.SPECULATION:
                raise ValueError("UNKNOWN quantity must remain explicitly speculative")
        else:
            if not isinstance(self.value, Decimal) or not self.value.is_finite():
                raise ValueError("known quantity value must be a finite Decimal")
            if kind is not QuantityKind.REACTION_ENTHALPY and self.value < 0:
                raise ValueError("resource and energy quantities cannot be negative")
            if kind in (QuantityKind.FEEDSTOCK_H2, QuantityKind.FEEDSTOCK_O2) and self.value <= 0:
                raise ValueError("required feedstock quantity must be positive")
        if kind in (QuantityKind.MINIMUM_ELECTRICITY, QuantityKind.UPSTREAM_ENERGY):
            if status is not QuantityStatus.UNKNOWN:
                raise ValueError("state-function output cannot substitute for device/upstream energy")
        if label is QuantityLabel.MEASUREMENT:
            if self.measurement_run_receipt_sha256 is None or not _DIGEST.fullmatch(
                self.measurement_run_receipt_sha256
            ):
                raise ValueError("measurement label requires a measurement run receipt")
        if not isinstance(self.source_body_authenticated, bool):
            raise ValueError("source_body_authenticated must be boolean")
        if label is QuantityLabel.SOURCE_TRANSCRIPTION:
            if not source_ids or not self.source_body_authenticated:
                raise ValueError("source transcription requires authenticated source-body bytes")
        elif self.source_body_authenticated:
            raise ValueError("authenticated source-body status requires SOURCE_TRANSCRIPTION label")
        if label is QuantityLabel.UNVERIFIED_SOURCE_VALUE and not source_ids:
            raise ValueError("unverified source value requires explicit source IDs")


@dataclass(frozen=True)
class ResourceLedger:
    ledger_id: str
    boundary: SystemBoundary
    quantities: tuple[ResourceQuantity, ...]
    evidence_receipt_sha256: str

    def __post_init__(self) -> None:
        if not _ID.fullmatch(self.ledger_id) or not self.ledger_id.startswith("LEDGER:"):
            raise ValueError("ledger_id must be a stable LEDGER:... identifier")
        if not isinstance(self.boundary, SystemBoundary):
            raise ValueError("boundary must be a typed SystemBoundary")
        self.boundary.__post_init__()
        quantities = tuple(self.quantities)
        if not quantities:
            raise ValueError("resource ledger cannot be empty")
        for quantity in quantities:
            if not isinstance(quantity, ResourceQuantity):
                raise ValueError("quantities must be typed ResourceQuantity records")
            quantity.__post_init__()
            if quantity.boundary_id != self.boundary.boundary_id:
                raise ValueError("quantity boundary does not match resource ledger boundary")
        ids = [item.quantity_id for item in quantities]
        if len(ids) != len(set(ids)):
            raise ValueError("resource ledger contains duplicate quantity IDs")
        by_kind = {item.kind: item for item in quantities}
        if len(by_kind) != len(quantities) or set(by_kind) != set(QuantityKind):
            raise ValueError("safe-water ledger requires exactly one quantity of every closed kind")
        expected = {
            QuantityKind.FEEDSTOCK_H2: (QuantityStatus.KNOWN, Decimal("1"), "mol", QuantityLabel.UNVERIFIED_SOURCE_VALUE),
            QuantityKind.FEEDSTOCK_O2: (QuantityStatus.KNOWN, Decimal("0.5"), "mol", QuantityLabel.UNVERIFIED_SOURCE_VALUE),
            QuantityKind.INPUT_MASS: (QuantityStatus.KNOWN, Decimal("18.01528"), "g", QuantityLabel.MODEL_OUTPUT),
            QuantityKind.PRODUCT_MASS: (QuantityStatus.KNOWN, Decimal("18.0153"), "g", QuantityLabel.MODEL_OUTPUT),
            QuantityKind.ROUNDING_RESIDUAL: (QuantityStatus.KNOWN, Decimal("0.00002"), "g", QuantityLabel.MODEL_OUTPUT),
            QuantityKind.REACTION_ENTHALPY: (QuantityStatus.KNOWN, Decimal("-285.830"), "kJ per 1 mol reaction extent", QuantityLabel.UNVERIFIED_SOURCE_VALUE),
            QuantityKind.HEAT_TO_SURROUNDINGS: (QuantityStatus.KNOWN, Decimal("285.830"), "kJ per 1 mol reaction extent", QuantityLabel.MODEL_OUTPUT),
            QuantityKind.SOURCE_UNCERTAINTY: (QuantityStatus.KNOWN, Decimal("0.040"), "kJ/mol", QuantityLabel.UNVERIFIED_SOURCE_VALUE),
            QuantityKind.MINIMUM_ELECTRICITY: (QuantityStatus.UNKNOWN, None, "kJ", QuantityLabel.SPECULATION),
            QuantityKind.UPSTREAM_ENERGY: (QuantityStatus.UNKNOWN, None, "kJ", QuantityLabel.SPECULATION),
        }
        for kind, domain in expected.items():
            item = by_kind[kind]
            if (item.status, item.value, item.unit, item.label) != domain:
                raise ValueError(f"{kind.value} violates closed water units/value/sign semantics")
        if by_kind[QuantityKind.FEEDSTOCK_H2].value != 2 * by_kind[QuantityKind.FEEDSTOCK_O2].value:
            raise ValueError("safe-water H2/O2 stoichiometric ratio must be exactly 2:1")
        if abs(by_kind[QuantityKind.ROUNDING_RESIDUAL].value) > Decimal("0.0001"):
            raise ValueError("safe-water mass residual exceeds tolerance")
        if by_kind[QuantityKind.REACTION_ENTHALPY].value >= 0 or by_kind[QuantityKind.HEAT_TO_SURROUNDINGS].value <= 0:
            raise ValueError("water enthalpy/heat sign convention mismatch")
        if not _DIGEST.fullmatch(self.evidence_receipt_sha256):
            raise ValueError("resource ledger requires a nonzero evidence receipt digest")
        if any(item.evidence_receipt_sha256 != self.evidence_receipt_sha256 for item in quantities):
            raise ValueError("quantity and ledger evidence receipts disagree")
        object.__setattr__(self, "quantities", quantities)
