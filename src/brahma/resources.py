"""Conservative resource and energy accounting for Brahma pathway estimates.

Simulation and analysis only. Nothing in this module measures, predicts, or
asserts a physical outcome, a yield, a device efficiency, or a capability. It
records what an estimate *claims*, inside a boundary the estimate is forced to
declare, and it preserves everything unestablished as UNKNOWN.

Three rules are load-bearing and are enforced by construction, not by
convention:

1. **Unknown is not zero.** An UNKNOWN quantity carries ``value is None`` and
   can never be coerced to a number. Summing a set that contains an UNKNOWN
   raises :class:`UnknownQuantityError` rather than skipping the term or
   substituting ``0``.
2. **An estimate without a declared boundary is not an estimate.** Every
   quantity names a :class:`SystemBoundary`, and every boundary must state both
   what it includes and what it excludes.
3. **No substitution.** A state-function change (``ENERGY_DELTA``) is not a
   required energy input (``ENERGY``); quantities are only ever summed with
   others of the same kind and the same unit.

Conserved quantities use :class:`decimal.Decimal` under an ``Inexact``-trapping
context, so a sum that could not be represented exactly raises instead of
silently rounding. ``float`` is rejected outright for conserved quantities.

Identifier grammar is deliberately identical in shape to the ledger identifiers
in ``src/brahma/schemas.py`` (Phase 1 R3):

    <PREFIX>:<SEGMENT>[:<SEGMENT>...]:v<N>

``BND``/``QTY``/``RLG`` are introduced here and do not exist in R3. ``SRC`` is
shared with R3 and is validated by the same grammar, so the two validators agree
on every ``SRC:`` identifier. This module deliberately does not import or
re-register R3's ``ID_PREFIXES``, so neither module can shadow the other.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from contextlib import contextmanager
from dataclasses import dataclass
from decimal import Decimal, Inexact, InvalidOperation, localcontext
from enum import Enum
import re
from typing import Any, Iterator, Sequence


# ---------------------------------------------------------------------------
# Identifiers
# ---------------------------------------------------------------------------

RESOURCE_ID_PREFIXES = ("BND", "QTY", "RLG", "SRC")

_MAX_ID_LENGTH = 256
_ID_SEGMENT = r"[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?"
_ID_VERSION = r"v[1-9][0-9]*"
_IDENTIFIER = re.compile(
    rf"(?P<prefix>[A-Z]{{3}}):(?:{_ID_SEGMENT}:)+(?P<version>{_ID_VERSION})"
)
_SHA256 = re.compile(r"[0-9a-f]{64}")
_ZERO_DIGEST = "0" * 64


def parse_resource_identifier(
    value: Any, prefix: str, field_name: str = "identifier"
) -> str:
    """Validate a resource identifier structurally and return it normalized.

    Raises ``ValueError`` unless ``value`` carries the requested prefix, at
    least one namespace segment, and a mandatory ``v<N>`` version suffix. The
    identifier is a structural label only: it asserts nothing about whether the
    thing it names exists, is correct, or was ever verified.
    """
    if prefix not in RESOURCE_ID_PREFIXES:
        raise ValueError(f"unknown resource identifier prefix {prefix!r}")
    if not isinstance(value, str):
        raise ValueError(f"{field_name} must be a string, got {type(value).__name__}")
    normalized = value.strip()
    if len(normalized) > _MAX_ID_LENGTH:
        raise ValueError(f"{field_name} must be at most {_MAX_ID_LENGTH} characters")
    match = _IDENTIFIER.fullmatch(normalized)
    if match is None:
        raise ValueError(
            f"{field_name} must match {prefix}:<SEGMENT>[:<SEGMENT>...]:v<N>; got {value!r}"
        )
    if match.group("prefix") != prefix:
        raise ValueError(
            f"{field_name} must use the {prefix}: prefix; got {match.group('prefix')!r}"
        )
    return normalized


def _nonblank(value: Any, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a nonblank string")
    return value.strip()


def _text_tuple(values: Any, field_name: str) -> tuple[str, ...]:
    if isinstance(values, (str, bytes, bytearray)):
        raise ValueError(f"{field_name} must be a sequence of strings, not a bare string")
    try:
        items = list(values)
    except TypeError as exc:
        raise ValueError(f"{field_name} must be an iterable of strings") from exc
    normalized = tuple(_nonblank(item, f"{field_name} entry") for item in items)
    if len(set(normalized)) != len(normalized):
        raise ValueError(f"{field_name} contains duplicate entries")
    return normalized


def _source_ids(values: Any, field_name: str) -> tuple[str, ...]:
    if isinstance(values, (str, bytes, bytearray)):
        raise ValueError(f"{field_name} must be a sequence of identifiers, not a bare string")
    try:
        items = list(values)
    except TypeError as exc:
        raise ValueError(f"{field_name} must be an iterable of identifiers") from exc
    normalized = tuple(
        parse_resource_identifier(item, "SRC", field_name) for item in items
    )
    if len(set(normalized)) != len(normalized):
        raise ValueError(f"{field_name} contains duplicate identifiers")
    return normalized


def _digest(value: Any, field_name: str) -> str:
    if not isinstance(value, str) or _SHA256.fullmatch(value) is None:
        raise ValueError(f"{field_name} must be a 64-character lowercase sha256 digest")
    if value == _ZERO_DIGEST:
        raise ValueError(f"{field_name} must not be the all-zero placeholder digest")
    return value


# ---------------------------------------------------------------------------
# Exact arithmetic
# ---------------------------------------------------------------------------

EXACT_PRECISION = 60


class ResourceAccountingError(Exception):
    """Base class for every refusal raised by this module at use time."""


class UnknownQuantityError(ResourceAccountingError):
    """Raised when arithmetic is attempted across an UNKNOWN quantity.

    This is the enforcement point for "unknown is not zero". It is an error and
    not a fallback: there is no value this module could return that would not be
    a lie about what is known.
    """


class InexactSumError(ResourceAccountingError):
    """Raised when a conserved-quantity sum could not be represented exactly."""


class UnitMismatchError(ResourceAccountingError):
    """Raised when quantities of one kind disagree about their unit."""


@contextmanager
def exact_arithmetic() -> Iterator[None]:
    """Decimal context in which any inexact result raises instead of rounding."""
    with localcontext() as ctx:
        ctx.prec = EXACT_PRECISION
        ctx.traps[Inexact] = True
        ctx.traps[InvalidOperation] = True
        yield


# ---------------------------------------------------------------------------
# Vocabulary
# ---------------------------------------------------------------------------


class QuantityStatus(str, Enum):
    KNOWN = "KNOWN"
    UNKNOWN = "UNKNOWN"


class QuantityLabel(str, Enum):
    """Provenance of a quantity's value. Not a confidence score."""

    MEASUREMENT = "MEASUREMENT"
    UNVERIFIED_SOURCE_VALUE = "UNVERIFIED_SOURCE_VALUE"
    MODEL_OUTPUT = "MODEL_OUTPUT"
    SPECULATION = "SPECULATION"


class QuantityKind(str, Enum):
    MASS = "MASS"
    AMOUNT_OF_SUBSTANCE = "AMOUNT_OF_SUBSTANCE"
    ENERGY = "ENERGY"
    ENERGY_DELTA = "ENERGY_DELTA"
    TIME = "TIME"
    COST = "COST"
    EQUIPMENT_COUNT = "EQUIPMENT_COUNT"


#: Kinds subject to a conservation law. These must be Decimal, never float.
CONSERVED_KINDS = frozenset(
    {
        QuantityKind.MASS,
        QuantityKind.AMOUNT_OF_SUBSTANCE,
        QuantityKind.ENERGY,
        QuantityKind.ENERGY_DELTA,
    }
)

#: Kinds whose value may legitimately be negative.
SIGNED_KINDS = frozenset({QuantityKind.ENERGY_DELTA})


# ---------------------------------------------------------------------------
# System boundary
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class SystemBoundary:
    """What an estimate counts and what it refuses to count.

    Both ``included`` and ``excluded`` are mandatory and non-empty. A boundary
    that excludes nothing has not been thought about, and an estimate whose
    exclusions are implied rather than stated is not an estimate.
    """

    boundary_id: str
    description: str
    included: tuple[str, ...]
    excluded: tuple[str, ...]
    physical_device_present: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "boundary_id",
            parse_resource_identifier(self.boundary_id, "BND", "boundary_id"),
        )
        object.__setattr__(
            self, "description", _nonblank(self.description, "boundary description")
        )
        included = _text_tuple(self.included, "included")
        excluded = _text_tuple(self.excluded, "excluded")
        if not included:
            raise ValueError("boundary must state at least one included term")
        if not excluded:
            raise ValueError(
                "boundary must state at least one excluded term; "
                "an estimate that excludes nothing has not declared a boundary"
            )
        overlap = sorted(set(included) & set(excluded))
        if overlap:
            raise ValueError(
                f"boundary cannot both include and exclude: {', '.join(overlap)}"
            )
        object.__setattr__(self, "included", included)
        object.__setattr__(self, "excluded", excluded)
        if not isinstance(self.physical_device_present, bool):
            raise ValueError("physical_device_present must be a boolean")
        if self.physical_device_present:
            raise ValueError(
                "Brahma v0 is simulation-only; a boundary may not declare a "
                "physical device inside it"
            )

    def summary(self) -> str:
        return (
            f"{self.boundary_id}: {self.description} | "
            f"includes {', '.join(self.included)} | "
            f"excludes {', '.join(self.excluded)}"
        )


# ---------------------------------------------------------------------------
# Quantities
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ResourceQuantity:
    """One accounted quantity, known or explicitly not known.

    An UNKNOWN quantity still declares its ``kind`` and ``unit``: you must be
    able to say *what* you failed to estimate, not merely that you failed.
    """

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
    evidence_receipt_sha256: str | None = None
    note: str = ""

    def __post_init__(self) -> None:
        try:
            kind = self.kind if isinstance(self.kind, QuantityKind) else QuantityKind(self.kind)
            status = (
                self.status
                if isinstance(self.status, QuantityStatus)
                else QuantityStatus(self.status)
            )
            label = (
                self.label if isinstance(self.label, QuantityLabel) else QuantityLabel(self.label)
            )
        except (TypeError, ValueError) as exc:
            raise ValueError("quantity kind, status and label must be typed") from exc
        object.__setattr__(self, "kind", kind)
        object.__setattr__(self, "status", status)
        object.__setattr__(self, "label", label)
        object.__setattr__(
            self,
            "quantity_id",
            parse_resource_identifier(self.quantity_id, "QTY", "quantity_id"),
        )
        object.__setattr__(
            self,
            "boundary_id",
            parse_resource_identifier(self.boundary_id, "BND", "boundary_id"),
        )
        object.__setattr__(self, "unit", _nonblank(self.unit, "unit"))
        object.__setattr__(self, "uncertainty", _nonblank(self.uncertainty, "uncertainty"))
        object.__setattr__(self, "falsifier", _nonblank(self.falsifier, "falsifier"))
        if not isinstance(self.note, str):
            raise ValueError("note must be a string")
        object.__setattr__(self, "note", self.note.strip())
        object.__setattr__(self, "source_ids", _source_ids(self.source_ids, "source_ids"))

        if status is QuantityStatus.UNKNOWN:
            if self.value is not None:
                raise ValueError(
                    "UNKNOWN quantity must carry value=None; unknown is not zero "
                    "and is not any other number"
                )
            if label is not QuantityLabel.SPECULATION:
                raise ValueError("UNKNOWN quantity must be labelled SPECULATION")
        else:
            if isinstance(self.value, float):
                raise ValueError(
                    "quantity value must be Decimal, not float; float arithmetic "
                    "is not exact for conserved quantities"
                )
            if not isinstance(self.value, Decimal):
                raise ValueError("KNOWN quantity value must be a Decimal")
            if not self.value.is_finite():
                raise ValueError("KNOWN quantity value must be finite")
            if label is QuantityLabel.SPECULATION:
                raise ValueError("a SPECULATION cannot be a KNOWN value")
            if kind not in SIGNED_KINDS and self.value < 0:
                raise ValueError(f"{kind.value} quantity cannot be negative")

        if label is QuantityLabel.MEASUREMENT:
            object.__setattr__(
                self,
                "evidence_receipt_sha256",
                _digest(self.evidence_receipt_sha256, "evidence_receipt_sha256"),
            )
        elif self.evidence_receipt_sha256 is not None:
            object.__setattr__(
                self,
                "evidence_receipt_sha256",
                _digest(self.evidence_receipt_sha256, "evidence_receipt_sha256"),
            )

        if label is QuantityLabel.UNVERIFIED_SOURCE_VALUE and not self.source_ids:
            raise ValueError("UNVERIFIED_SOURCE_VALUE requires at least one source id")
        if label in (QuantityLabel.MODEL_OUTPUT, QuantityLabel.SPECULATION) and self.source_ids:
            raise ValueError(
                f"{label.value} quantity cannot claim source transcription ids; "
                "it was not read off a source"
            )

    @property
    def is_known(self) -> bool:
        return self.status is QuantityStatus.KNOWN

    @property
    def reason(self) -> str:
        """Why this quantity is unknown, or how well it is known."""
        return self.uncertainty

    def require_value(self) -> Decimal:
        """Return the Decimal value, or refuse.

        This is the only supported way to get a number out of a quantity. There
        is no ``value_or_zero``, and there never will be.
        """
        if not self.is_known:
            raise UnknownQuantityError(
                f"{self.quantity_id} ({self.kind.value}) is UNKNOWN: {self.uncertainty}"
            )
        assert isinstance(self.value, Decimal)  # guaranteed by __post_init__
        return self.value


def unknown_quantity(
    quantity_id: str,
    kind: QuantityKind | str,
    unit: str,
    boundary_id: str,
    reason: str,
    falsifier: str = "reject any coercion of this unknown to zero or to a default",
    note: str = "",
) -> ResourceQuantity:
    """Build the conservative record for something that was not estimated."""
    return ResourceQuantity(
        quantity_id=quantity_id,
        kind=kind,
        status=QuantityStatus.UNKNOWN,
        value=None,
        unit=unit,
        boundary_id=boundary_id,
        label=QuantityLabel.SPECULATION,
        uncertainty=reason,
        falsifier=falsifier,
        note=note,
    )


def sum_quantities(quantities: Sequence[ResourceQuantity]) -> Decimal:
    """Exact Decimal sum over quantities of one kind and one unit.

    Refuses rather than degrades:
      * any UNKNOWN member raises :class:`UnknownQuantityError`;
      * mixed kinds or mixed units raise :class:`UnitMismatchError`;
      * a result that cannot be represented exactly raises
        :class:`InexactSumError`.
    """
    items = list(quantities)
    if not items:
        raise UnknownQuantityError(
            "cannot sum an empty quantity set; an absent estimate is not zero"
        )
    kinds = {item.kind for item in items}
    if len(kinds) != 1:
        raise UnitMismatchError(
            "refusing to sum across kinds: " + ", ".join(sorted(k.value for k in kinds))
        )
    units = {item.unit for item in items}
    if len(units) != 1:
        raise UnitMismatchError(
            "refusing to sum across units: " + ", ".join(sorted(units))
        )
    values = [item.require_value() for item in items]
    try:
        with exact_arithmetic():
            total = values[0]
            for value in values[1:]:
                total = total + value
            return total
    except Inexact as exc:
        raise InexactSumError(
            "conserved-quantity sum is not exactly representable at "
            f"{EXACT_PRECISION} digits"
        ) from exc


def balance(
    inputs: Sequence[ResourceQuantity], outputs: Sequence[ResourceQuantity]
) -> Decimal:
    """Exact ``sum(inputs) - sum(outputs)``. Raises if anything is UNKNOWN."""
    # sum_quantities enforces same-kind/same-unit WITHIN each side. Without
    # this, the two sides were never compared to each other, so a kilogram in
    # against a gram out reported a closed balance, and an ENERGY_DELTA could
    # stand in for an ENERGY requirement by the one route ledger.total() closes.
    sides = [q for q in list(inputs) + list(outputs)]
    kinds = {q.kind for q in sides}
    units = {q.unit for q in sides}
    if len(kinds) > 1 or len(units) > 1:
        raise UnitMismatchError(
            "balance requires one kind and one unit across both sides; got "
            f"kinds={sorted(k.value for k in kinds)} units={sorted(units)}"
        )
    total_in = sum_quantities(inputs)
    total_out = sum_quantities(outputs)
    try:
        with exact_arithmetic():
            return total_in - total_out
    except Inexact as exc:
        raise InexactSumError("balance is not exactly representable") from exc


# ---------------------------------------------------------------------------
# Ledger
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ResourceLedger:
    """A boundary plus the quantities accounted inside it.

    A ledger is never empty. "I estimated nothing" is expressed as a ledger of
    UNKNOWN quantities, not as an absent or empty ledger, because an empty
    ledger reads as "nothing is required".
    """

    ledger_id: str
    boundary: SystemBoundary
    quantities: tuple[ResourceQuantity, ...]
    note: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(
            self, "ledger_id", parse_resource_identifier(self.ledger_id, "RLG", "ledger_id")
        )
        if not isinstance(self.boundary, SystemBoundary):
            raise ValueError("ledger boundary must be a typed SystemBoundary")
        try:
            quantities = tuple(self.quantities)
        except TypeError as exc:
            raise ValueError("quantities must be an iterable of ResourceQuantity") from exc
        if not quantities:
            raise ValueError(
                "resource ledger cannot be empty; record UNKNOWN quantities instead "
                "of omitting them"
            )
        for quantity in quantities:
            if not isinstance(quantity, ResourceQuantity):
                raise ValueError("quantities must be typed ResourceQuantity records")
            if quantity.boundary_id != self.boundary.boundary_id:
                raise ValueError(
                    f"{quantity.quantity_id} is accounted against "
                    f"{quantity.boundary_id}, not the ledger boundary "
                    f"{self.boundary.boundary_id}"
                )
        ids = [item.quantity_id for item in quantities]
        duplicates = sorted({value for value in ids if ids.count(value) > 1})
        if duplicates:
            raise ValueError(
                "resource ledger contains duplicate quantity ids: " + ", ".join(duplicates)
            )
        object.__setattr__(self, "quantities", quantities)
        if not isinstance(self.note, str):
            raise ValueError("note must be a string")
        object.__setattr__(self, "note", self.note.strip())

    # -- lookup ------------------------------------------------------------

    def by_kind(self, kind: QuantityKind) -> tuple[ResourceQuantity, ...]:
        return tuple(item for item in self.quantities if item.kind is kind)

    def quantity(self, quantity_id: str) -> ResourceQuantity:
        wanted = parse_resource_identifier(quantity_id, "QTY", "quantity_id")
        for item in self.quantities:
            if item.quantity_id == wanted:
                return item
        raise KeyError(wanted)

    def unknown_quantities(self) -> tuple[ResourceQuantity, ...]:
        return tuple(item for item in self.quantities if not item.is_known)

    def unknown_kinds(self) -> tuple[QuantityKind, ...]:
        seen: list[QuantityKind] = []
        for item in self.unknown_quantities():
            if item.kind not in seen:
                seen.append(item.kind)
        return tuple(seen)

    # -- arithmetic --------------------------------------------------------

    def total(self, kind: QuantityKind) -> Decimal:
        """Exact total for one kind. Raises if that kind is absent or unknown.

        Absence raises rather than returning zero: a kind that was never
        accounted is not a kind that totals nothing. Only quantities of exactly
        this kind are summed, so an ``ENERGY_DELTA`` can never stand in for a
        required ``ENERGY`` input.
        """
        items = self.by_kind(kind)
        if not items:
            raise UnknownQuantityError(
                f"{kind.value} is not accounted in {self.ledger_id}; "
                "an unaccounted kind is not zero"
            )
        return sum_quantities(items)

    def total_or_none(self, kind: QuantityKind) -> Decimal | None:
        """Soft form of :meth:`total`. Returns ``None``, never ``0``, on UNKNOWN."""
        try:
            return self.total(kind)
        except UnknownQuantityError:
            return None

    def mass_balance(self) -> Decimal:
        """Exact mass balance. Raises unless every MASS quantity is known."""
        return self.total(QuantityKind.MASS)


# ---------------------------------------------------------------------------
# Estimator interface
# ---------------------------------------------------------------------------


class ResourceEstimator(ABC):
    """Produce a :class:`ResourceLedger` for a pathway, inside a stated boundary.

    ``boundary`` is abstract on purpose: an implementation cannot exist without
    declaring what it counts and what it leaves out. An estimator that cannot
    estimate a kind must emit an UNKNOWN quantity for it rather than omit it.
    """

    @property
    @abstractmethod
    def boundary(self) -> SystemBoundary:
        """The system boundary every ledger from this estimator is drawn in."""

    @abstractmethod
    def estimate(self, pathway: Any) -> ResourceLedger:
        """Return a ledger for ``pathway``. Must never invent a value."""

    def _check(self, ledger: ResourceLedger) -> ResourceLedger:
        if ledger.boundary != self.boundary:
            raise ValueError(
                f"{type(self).__name__} returned a ledger drawn in "
                f"{ledger.boundary.boundary_id}, not its declared boundary "
                f"{self.boundary.boundary_id}"
            )
        return ledger


#: The boundary used when nothing has been estimated at all.
NULL_BOUNDARY = SystemBoundary(
    boundary_id="BND:BRAHMA:NULL_ESTIMATE:v1",
    description=(
        "No estimate was performed. The boundary is declared so that the "
        "absence of an estimate is itself accounted, rather than implied."
    ),
    included=("the pathway record as written",),
    excluded=(
        "every physical quantity",
        "every process design",
        "every yield, efficiency or rate",
        "every upstream or downstream stage",
        "every equipment, facility and operator requirement",
        "every safety determination",
    ),
)

_UNKNOWN_UNITS: dict[QuantityKind, str] = {
    QuantityKind.MASS: "kg",
    QuantityKind.AMOUNT_OF_SUBSTANCE: "mol",
    QuantityKind.ENERGY: "J",
    QuantityKind.ENERGY_DELTA: "J",
    QuantityKind.TIME: "s",
    QuantityKind.COST: "USD",
    QuantityKind.EQUIPMENT_COUNT: "count",
}


def _slug(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9]+", "_", str(value)).strip("_")
    return (cleaned or "UNNAMED")[:48].upper()


class UnknownResourceEstimator(ResourceEstimator):
    """The conservative default: every kind is UNKNOWN, each with a reason.

    This is what an un-analysed pathway is entitled to. It is deliberately not
    an empty ledger and deliberately not zero.
    """

    def __init__(self, boundary: SystemBoundary | None = None) -> None:
        self._boundary = boundary if boundary is not None else NULL_BOUNDARY

    @property
    def boundary(self) -> SystemBoundary:
        return self._boundary

    def estimate(self, pathway: Any) -> ResourceLedger:
        tag = _slug(getattr(pathway, "pathway_id", "UNNAMED"))
        quantities = tuple(
            unknown_quantity(
                quantity_id=f"QTY:{tag}:{kind.value}:v1",
                kind=kind,
                unit=_UNKNOWN_UNITS[kind],
                boundary_id=self._boundary.boundary_id,
                reason=(
                    f"no {kind.value.lower().replace('_', ' ')} estimate has been "
                    "performed for this pathway; unknown is not zero"
                ),
            )
            for kind in QuantityKind
        )
        return self._check(
            ResourceLedger(
                ledger_id=f"RLG:{tag}:UNESTIMATED:v1",
                boundary=self._boundary,
                quantities=quantities,
                note="No estimate performed. Every kind is recorded UNKNOWN.",
            )
        )


#: Boundary for values a pathway record simply asserts about itself.
DECLARED_BOUNDARY = SystemBoundary(
    boundary_id="BND:BRAHMA:PATHWAY_DECLARED:v1",
    description=(
        "Only the energy and cost figures the pathway record already asserts, "
        "taken at face value and transcribed exactly."
    ),
    included=(
        "the pathway's own estimated_energy_j figure",
        "the pathway's own estimated_cost_usd figure",
    ),
    excluded=(
        "any validation of those figures",
        "equipment, facilities and operators",
        "yield, efficiency, kinetics and rate",
        "upstream feedstock production",
        "downstream handling and disposal",
        "schedule and duration",
        "every safety determination",
    ),
)


class DeclaredValueEstimator(ResourceEstimator):
    """Lift a pathway's own ``estimated_*`` fields into a typed ledger.

    ``None`` becomes an UNKNOWN quantity, never ``0``. Values that arrive as
    ``float`` are converted with ``Decimal(str(value))`` so the printed decimal
    figure is preserved rather than its binary approximation, and they are
    labelled ``MODEL_OUTPUT`` with that conversion recorded in ``note``.

    This estimator validates nothing. It only makes an existing assertion
    typed, bounded and auditable.
    """

    def __init__(self, boundary: SystemBoundary | None = None) -> None:
        self._boundary = boundary if boundary is not None else DECLARED_BOUNDARY

    @property
    def boundary(self) -> SystemBoundary:
        return self._boundary

    def _declared(
        self, tag: str, kind: QuantityKind, unit: str, raw: Any, source_field: str
    ) -> ResourceQuantity:
        quantity_id = f"QTY:{tag}:{kind.value}:v1"
        if raw is None:
            return unknown_quantity(
                quantity_id=quantity_id,
                kind=kind,
                unit=unit,
                boundary_id=self._boundary.boundary_id,
                reason=(
                    f"pathway declares {source_field}=None, meaning not estimated; "
                    "this is not an estimate of zero"
                ),
            )
        if isinstance(raw, Decimal):
            value = raw
            note = f"transcribed from {source_field} (already Decimal)"
        elif isinstance(raw, bool) or not isinstance(raw, (int, float)):
            raise ValueError(
                f"{source_field} must be a number or None, got {type(raw).__name__}"
            )
        else:
            value = Decimal(str(raw))
            note = (
                f"converted from {source_field}={raw!r} via Decimal(str(...)); "
                "the source field is a float and is not exact"
            )
        return ResourceQuantity(
            quantity_id=quantity_id,
            kind=kind,
            status=QuantityStatus.KNOWN,
            value=value,
            unit=unit,
            boundary_id=self._boundary.boundary_id,
            label=QuantityLabel.MODEL_OUTPUT,
            uncertainty=(
                "asserted by the pathway record; not independently checked, "
                "not measured, no stated interval"
            ),
            falsifier=(
                "reject on unit mismatch, boundary mismatch, or disagreement "
                "with the pathway record it was transcribed from"
            ),
            note=note,
        )

    def estimate(self, pathway: Any) -> ResourceLedger:
        tag = _slug(getattr(pathway, "pathway_id", "UNNAMED"))
        quantities: list[ResourceQuantity] = [
            self._declared(
                tag,
                QuantityKind.ENERGY,
                "J",
                getattr(pathway, "estimated_energy_j", None),
                "estimated_energy_j",
            ),
            self._declared(
                tag,
                QuantityKind.COST,
                "USD",
                getattr(pathway, "estimated_cost_usd", None),
                "estimated_cost_usd",
            ),
        ]
        for kind in (
            QuantityKind.MASS,
            QuantityKind.AMOUNT_OF_SUBSTANCE,
            QuantityKind.ENERGY_DELTA,
            QuantityKind.TIME,
            QuantityKind.EQUIPMENT_COUNT,
        ):
            quantities.append(
                unknown_quantity(
                    quantity_id=f"QTY:{tag}:{kind.value}:v1",
                    kind=kind,
                    unit=_UNKNOWN_UNITS[kind],
                    boundary_id=self._boundary.boundary_id,
                    reason=(
                        f"{kind.value.lower().replace('_', ' ')} is outside this "
                        "estimator's declared boundary and was not estimated"
                    ),
                )
            )
        return self._check(
            ResourceLedger(
                ledger_id=f"RLG:{tag}:DECLARED:v1",
                boundary=self._boundary,
                quantities=tuple(quantities),
                note="Pathway-declared figures only; nothing here is validated.",
            )
        )


#: Boundary for dimensions assessed from the pathway record's own fields
#: (equipment list, evidence_state, uncertainty list). The record is the
#: boundary: what it names is inside, everything else is outside.
RECORD_BOUNDARY = SystemBoundary(
    boundary_id="BND:BRAHMA:PATHWAY_RECORD:v1",
    description=(
        "The pathway record as written. What the record names is inside; "
        "everything the record does not name is outside and unaccounted."
    ),
    included=(
        "the pathway's declared evidence_state",
        "the pathway's declared equipment list",
        "the pathway's declared required_inputs list",
        "the pathway's declared uncertainties and blockers",
    ),
    excluded=(
        "any check that the declared items are correct or complete",
        "access to, availability of or calibration of any named equipment",
        "procurement and supply of any named input",
        "every physical quantity",
        "every safety determination",
    ),
)
