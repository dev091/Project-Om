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
_SOURCE_IDS = (
    "SRC:WAT:PNA:PERIODIC:v1",
    "SRC:WAT:PNA:ISOTOPE:v1",
    "SRC:WAT:TRANSCRIPTION:v1",
)
_BOUNDARY_ID = "BOUNDARY:WAT:ANALYTICAL:v1"
_BOUNDARY_DESCRIPTION = "One-mole endpoint at 298.15 K and 1 bar from existing H2/O2"
_BOUNDARY_INCLUDED = (
    "stoichiometric feedstock", "rounded molar masses", "reaction enthalpy",
)
_BOUNDARY_EXCLUDED = (
    "equipment", "kinetics", "yield", "efficiency", "upstream production",
)
_COMMON_UNCERTAINTY = "preserved explicitly; no new measurement"
_COMMON_FALSIFIER = "reject on unit, boundary, arithmetic, source, or receipt mismatch"
_UNKNOWN_UNCERTAINTY = "not established; unknown is not zero"
_UNKNOWN_FALSIFIER = "reject null-to-zero or enthalpy substitution"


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
        if self.boundary_id != _BOUNDARY_ID:
            raise ValueError("boundary_id is outside the closed safe-water vocabulary")
        if self.description != _BOUNDARY_DESCRIPTION:
            raise ValueError("boundary description is outside the closed analytical semantics")
        if not isinstance(self.included, tuple) or self.included != _BOUNDARY_INCLUDED:
            raise ValueError("boundary included terms must match the closed analytical boundary")
        if not isinstance(self.excluded, tuple) or self.excluded != _BOUNDARY_EXCLUDED:
            raise ValueError("boundary excluded terms must preserve all physical/process exclusions")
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

    def __post_init__(self) -> None:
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
        expected_ids = {
            QuantityKind.FEEDSTOCK_H2: "QTY:WAT:H2_INPUT:v1",
            QuantityKind.FEEDSTOCK_O2: "QTY:WAT:O2_INPUT:v1",
            QuantityKind.INPUT_MASS: "QTY:WAT:INPUT_MASS:v1",
            QuantityKind.PRODUCT_MASS: "QTY:WAT:WATER_MASS:v1",
            QuantityKind.ROUNDING_RESIDUAL: "QTY:WAT:MASS_RESIDUAL:v1",
            QuantityKind.REACTION_ENTHALPY: "QTY:WAT:DELTA_H:v1",
            QuantityKind.HEAT_TO_SURROUNDINGS: "QTY:WAT:HEAT_SURROUNDINGS:v1",
            QuantityKind.SOURCE_UNCERTAINTY: "QTY:WAT:SOURCE_UNCERTAINTY:v1",
            QuantityKind.MINIMUM_ELECTRICITY: "QTY:WAT:MIN_ELECTRICITY:v1",
            QuantityKind.UPSTREAM_ENERGY: "QTY:WAT:UPSTREAM_ENERGY:v1",
        }
        if self.quantity_id != expected_ids[kind]:
            raise ValueError("quantity_id does not match the closed quantity kind")
        if self.boundary_id != _BOUNDARY_ID:
            raise ValueError("quantity boundary is outside the closed safe-water boundary")
        if not isinstance(self.source_ids, tuple):
            raise TypeError("source_ids must be an immutable tuple")
        if not isinstance(self.authorized_source_ids, tuple):
            raise TypeError("authorized_source_ids must be an immutable tuple")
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
        if authorized != _SOURCE_IDS:
            raise ValueError("authorized_source_ids differ from the closed evidence identities")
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
        elif self.measurement_run_receipt_sha256 is not None:
            raise ValueError("non-measurement quantity cannot carry a measurement receipt")
        if label is QuantityLabel.SOURCE_TRANSCRIPTION:
            raise ValueError("source transcription is unavailable without repository-authenticated source-body bytes")
        if label is QuantityLabel.UNVERIFIED_SOURCE_VALUE and not source_ids:
            raise ValueError("unverified source value requires explicit source IDs")
        if label is QuantityLabel.UNVERIFIED_SOURCE_VALUE and source_ids != _SOURCE_IDS:
            raise ValueError("unverified source value must retain all fixed source IDs")
        if label in (QuantityLabel.MODEL_OUTPUT, QuantityLabel.SPECULATION) and source_ids:
            raise ValueError("model/speculation quantities cannot claim source transcription IDs")
        expected_epistemics = (
            (_UNKNOWN_UNCERTAINTY, _UNKNOWN_FALSIFIER)
            if status is QuantityStatus.UNKNOWN
            else (_COMMON_UNCERTAINTY, _COMMON_FALSIFIER)
        )
        if (self.uncertainty, self.falsifier) != expected_epistemics:
            raise ValueError("quantity epistemic semantics differ from the closed policy")


@dataclass(frozen=True)
class ResourceLedger:
    ledger_id: str
    boundary: SystemBoundary
    quantities: tuple[ResourceQuantity, ...]
    evidence_receipt_sha256: str

    def __post_init__(self) -> None:
        if self.ledger_id != "LEDGER:WAT:RESOURCE:v1":
            raise ValueError("ledger_id differs from the closed safe-water ledger identity")
        if not isinstance(self.boundary, SystemBoundary):
            raise ValueError("boundary must be a typed SystemBoundary")
        self.boundary.__post_init__()
        if not isinstance(self.quantities, tuple):
            raise TypeError("resource quantities must be an immutable tuple")
        quantities = self.quantities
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
