"""Typed Particle/Nuclear/Atomic validation for the Phase 1 water boundary.

This module validates declarations and emits analytical receipts.  It does not
model a physical reaction, infer isotope identity, or establish creation of
matter.  The first implementation is intentionally bounded to H/O chemistry.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from enum import Enum
from fractions import Fraction
from hashlib import sha256
from pathlib import PurePosixPath
import re
from typing import Mapping
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from .schemas import EvidenceState


_HEX_40 = re.compile(r"^[0-9a-f]{40}$")
_HEX_64 = re.compile(r"^[0-9a-f]{64}$")
_STABLE_ID = re.compile(r"^[A-Z][A-Z0-9_-]*(?::[A-Za-z0-9][A-Za-z0-9._-]*)+$")
_FORMULA_TOKEN = re.compile(r"([A-Z][a-z]?)([1-9][0-9]*)?")
_ELEMENTS = {"H": ("hydrogen", 1), "O": ("oxygen", 8)}


def _nonblank(value: str, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a nonblank string")
    return value.strip()


def _stable_id(value: str, field_name: str) -> str:
    value = _nonblank(value, field_name)
    if not _STABLE_ID.fullmatch(value):
        raise ValueError(f"{field_name} must be a stable namespaced identifier")
    return value


def canonical_source_locator(locator: str) -> str:
    """Return an HTTPS source identity, excluding known presentation aliases."""

    value = _nonblank(locator, "canonical_url")
    parsed = urlsplit(value)
    if parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password:
        raise ValueError("canonical_url must be an unauthenticated-user-free HTTPS URL")
    if parsed.fragment:
        raise ValueError("canonical_url must not contain a fragment alias")
    query = parse_qsl(parsed.query, keep_blank_values=True)
    if any(key.lower() in {"alias", "utm_source", "utm_medium", "utm_campaign"} for key, _ in query):
        raise ValueError("canonical_url contains a source alias/tracking parameter")
    normalized_path = parsed.path.rstrip("/") or "/"
    return urlunsplit((parsed.scheme, parsed.netloc.lower(), normalized_path, urlencode(query), ""))


class IsotopeStatus(str, Enum):
    UNRESOLVED = "UNRESOLVED"
    REFERENCE_RANGE_ONLY = "REFERENCE_RANGE_ONLY"
    SAMPLE_MEASURED = "SAMPLE_MEASURED"
    MODELED = "MODELED"


class ProcessClass(str, Enum):
    CHEMICAL_REARRANGEMENT = "CHEMICAL_REARRANGEMENT"


class ReceiptStatus(str, Enum):
    PASS = "PASS"
    REJECT = "REJECT"
    UNRESOLVED = "UNRESOLVED"
    NOT_EVALUATED = "NOT_EVALUATED"


@dataclass(frozen=True)
class ValidationReceipt:
    status: ReceiptStatus
    basis: str

    def __bool__(self) -> bool:
        raise TypeError("validation receipts are not booleans; compare status explicitly")

    @property
    def passed(self) -> bool:
        return self.status is ReceiptStatus.PASS


@dataclass(frozen=True)
class SourceBinding:
    source_id: str
    canonical_url: str
    accessed_date: str
    content_sha256: str | None = None
    content_hash_status: str | None = None
    retrieval_authenticated: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, "source_id", _stable_id(self.source_id, "source_id"))
        object.__setattr__(self, "canonical_url", canonical_source_locator(self.canonical_url))
        try:
            date.fromisoformat(self.accessed_date)
        except (TypeError, ValueError) as exc:
            raise ValueError("accessed_date must be ISO YYYY-MM-DD") from exc
        digest = self.content_sha256
        unavailable = self.content_hash_status == "EXPLICITLY_UNAVAILABLE"
        if (digest is None) == (not unavailable):
            raise ValueError(
                "provide exactly one of content_sha256 or EXPLICITLY_UNAVAILABLE content_hash_status"
            )
        if digest is not None and not _HEX_64.fullmatch(digest):
            raise ValueError("content_sha256 must be 64 lowercase hexadecimal characters")
        if not isinstance(self.retrieval_authenticated, bool):
            raise ValueError("retrieval_authenticated must be boolean")


@dataclass(frozen=True)
class RunArtifactBinding:
    run_id: str
    execution_reference: str
    artifact_path: str
    artifact_sha256: str
    source_revision: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "run_id", _nonblank(self.run_id, "run_id"))
        object.__setattr__(
            self, "execution_reference", _nonblank(self.execution_reference, "execution_reference")
        )
        path = PurePosixPath(_nonblank(self.artifact_path, "artifact_path"))
        if path.is_absolute() or ".." in path.parts:
            raise ValueError("artifact_path must be a repository-relative path")
        object.__setattr__(self, "artifact_path", str(path))
        if not _HEX_64.fullmatch(self.artifact_sha256):
            raise ValueError("artifact_sha256 must be 64 lowercase hexadecimal characters")
        if not _HEX_40.fullmatch(self.source_revision):
            raise ValueError("source_revision must be a 40-character Git commit SHA")


def verify_artifact_bytes(binding: RunArtifactBinding, payload: bytes) -> None:
    """Raise unless retrieved artifact bytes match their declared binding."""

    if not isinstance(payload, bytes):
        raise TypeError("artifact payload must be bytes")
    if sha256(payload).hexdigest() != binding.artifact_sha256:
        raise ValueError("artifact bytes do not match artifact_sha256")


def verify_source_bytes(binding: SourceBinding, payload: bytes) -> None:
    """Verify source bytes when a digest is available; unknown remains explicit."""

    if binding.content_sha256 is None:
        raise ValueError("source bytes cannot be authenticated: hash is explicitly unavailable")
    if not isinstance(payload, bytes):
        raise TypeError("source payload must be bytes")
    if sha256(payload).hexdigest() != binding.content_sha256:
        raise ValueError("source bytes do not match content_sha256")


@dataclass(frozen=True)
class ElementIdentity:
    element_id: str
    symbol: str
    name: str
    atomic_number_z: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "element_id", _stable_id(self.element_id, "element_id"))
        expected = _ELEMENTS.get(self.symbol)
        if expected is None:
            raise ValueError("Phase 1 PNA identity is bounded to H and O")
        if (self.name.lower(), self.atomic_number_z) != expected:
            raise ValueError("element symbol/name/atomic-number identity contradiction")
        if self.element_id != f"EL:{self.symbol}":
            raise ValueError("element_id must bind the declared element symbol")


@dataclass(frozen=True)
class ElementAmount:
    element_id: str
    multiplicity: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "element_id", _stable_id(self.element_id, "element_id"))
        if isinstance(self.multiplicity, bool) or not isinstance(self.multiplicity, int) or self.multiplicity < 1:
            raise ValueError("multiplicity must be a positive integer")


def _formula_inventory(formula: str) -> dict[str, int]:
    formula = _nonblank(formula, "formula")
    result: dict[str, int] = {}
    position = 0
    for match in _FORMULA_TOKEN.finditer(formula):
        if match.start() != position:
            raise ValueError("formula is not a supported neutral H/O formula")
        symbol, count = match.groups()
        if symbol not in _ELEMENTS:
            raise ValueError("formula contains an element outside the Phase 1 H/O boundary")
        result[symbol] = result.get(symbol, 0) + int(count or "1")
        position = match.end()
    if position != len(formula) or not result:
        raise ValueError("formula is not a supported neutral H/O formula")
    return result


@dataclass(frozen=True)
class SpeciesIdentity:
    species_id: str
    formula: str
    phase: str
    role: str
    coefficient: Fraction
    net_charge_e: int
    elements: tuple[ElementAmount, ...]
    electron_count: int | None
    isotope_status: IsotopeStatus = IsotopeStatus.UNRESOLVED

    def __post_init__(self) -> None:
        object.__setattr__(self, "species_id", _stable_id(self.species_id, "species_id"))
        if self.phase not in {"gas", "liquid"} or self.role not in {"reactant", "product"}:
            raise ValueError("phase/role is outside the bounded water process")
        coefficient = self.coefficient if isinstance(self.coefficient, Fraction) else Fraction(self.coefficient)
        if coefficient == 0 or (self.role == "reactant") != (coefficient < 0):
            raise ValueError("coefficient sign must agree with reactant/product role")
        object.__setattr__(self, "coefficient", coefficient)
        if isinstance(self.net_charge_e, bool) or not isinstance(self.net_charge_e, int):
            raise ValueError("net_charge_e must be an integer number of elementary charges")
        if self.net_charge_e != 0:
            raise ValueError("the bounded water species contract requires explicit neutral species")
        elements = tuple(self.elements)
        if not elements or len({item.element_id for item in elements}) != len(elements):
            raise ValueError("species element inventory must be nonempty and unique")
        object.__setattr__(self, "elements", elements)
        isotope_status = IsotopeStatus(self.isotope_status)
        object.__setattr__(self, "isotope_status", isotope_status)


@dataclass(frozen=True)
class IsotopeState:
    status: IsotopeStatus = IsotopeStatus.UNRESOLVED
    sample_id: str | None = None
    mass_number_a: int | None = None
    neutron_number_n: int | None = None
    nuclide_symbol: str | None = None
    nuclear_state: str | None = None
    isotopologue: str | None = None
    nuclide_fractions: tuple[tuple[str, str], ...] | None = None

    def __post_init__(self) -> None:
        status = IsotopeStatus(self.status)
        object.__setattr__(self, "status", status)
        typed = (
            self.sample_id,
            self.mass_number_a,
            self.neutron_number_n,
            self.nuclide_symbol,
            self.nuclear_state,
            self.isotopologue,
            self.nuclide_fractions,
        )
        if status is IsotopeStatus.UNRESOLVED and any(value is not None for value in typed):
            raise ValueError("UNRESOLVED isotope state requires every isotope/sample field to remain null")
        if status is not IsotopeStatus.UNRESOLVED:
            raise ValueError("resolved isotope states require a separately reviewed sample contract")


@dataclass(frozen=True)
class ProcessIdentity:
    process_class: ProcessClass = ProcessClass.CHEMICAL_REARRANGEMENT
    feedstock_basis: str = "EXISTING_H2_AND_O2"
    matter_creation_claim: bool = False
    nuclear_transformation_claim: bool = False
    nuclear_equation: str | None = None
    nuclear_q_value: str | None = None
    radiation_products: tuple[str, ...] = ()
    physical_execution: bool = False

    def __post_init__(self) -> None:
        process_class = ProcessClass(self.process_class)
        object.__setattr__(self, "process_class", process_class)
        if self.feedstock_basis != "EXISTING_H2_AND_O2":
            raise ValueError("water benchmark requires existing H2/O2 feedstock")
        if any((self.matter_creation_claim, self.nuclear_transformation_claim, self.physical_execution)):
            raise ValueError("bounded process is digital chemical accounting only")
        if self.nuclear_equation is not None or self.nuclear_q_value is not None or self.radiation_products:
            raise ValueError("chemical rearrangement cannot carry nuclear-process fields")


@dataclass(frozen=True)
class PNAValidationRequest:
    benchmark_id: str
    elements: tuple[ElementIdentity, ...]
    species: tuple[SpeciesIdentity, ...]
    isotope_state: IsotopeState
    process: ProcessIdentity
    sources: tuple[SourceBinding, ...]
    artifact: RunArtifactBinding
    requested_evidence_state: EvidenceState = EvidenceState.SPECULATIVE

    def __post_init__(self) -> None:
        if self.benchmark_id != "water-reference-1mol-v1":
            raise ValueError("unknown PNA benchmark_id")
        for name in ("elements", "species", "sources"):
            value = tuple(getattr(self, name))
            if not value:
                raise ValueError(f"{name} must be nonempty")
            object.__setattr__(self, name, value)
        if len({item.element_id for item in self.elements}) != len(self.elements):
            raise ValueError("duplicate element identity")
        if len({item.species_id for item in self.species}) != len(self.species):
            raise ValueError("duplicate species identity")
        if len({item.source_id for item in self.sources}) != len(self.sources):
            raise ValueError("duplicate source identity")
        if not isinstance(self.isotope_state, IsotopeState):
            raise ValueError("isotope_state must be a typed IsotopeState")
        if not isinstance(self.process, ProcessIdentity):
            raise ValueError("process must be a typed ProcessIdentity")
        if not isinstance(self.artifact, RunArtifactBinding):
            raise ValueError("artifact must be a typed RunArtifactBinding")
        locators = [item.canonical_url for item in self.sources]
        if len(locators) != len(set(locators)):
            raise ValueError("source aliases do not establish independent provenance")
        state = EvidenceState(self.requested_evidence_state)
        object.__setattr__(self, "requested_evidence_state", state)
        if state is not EvidenceState.SPECULATIVE:
            raise ValueError("caller-supplied evidence promotion is forbidden")


@dataclass(frozen=True)
class PNAValidationReport:
    benchmark_id: str
    element_balance: ValidationReceipt
    charge_balance: ValidationReceipt
    isotope_identity: ValidationReceipt
    nuclide_balance: ValidationReceipt
    process_boundary: ValidationReceipt
    provenance_binding: ValidationReceipt
    derived_evidence_state: EvidenceState
    physical_execution: bool = False


def validate_pna_request(
    request: PNAValidationRequest,
    *,
    artifact_payload: bytes,
    source_payloads: Mapping[str, bytes] | None = None,
) -> PNAValidationReport:
    """Validate one typed analytical declaration and derive non-physical receipts."""

    verify_artifact_bytes(request.artifact, artifact_payload)
    payloads = source_payloads or {}
    hash_unavailable = []
    for source in request.sources:
        if not source.retrieval_authenticated:
            raise ValueError(f"source {source.source_id} retrieval is not authenticated")
        if source.content_sha256 is None:
            hash_unavailable.append(source.source_id)
        else:
            if source.source_id not in payloads:
                raise ValueError(
                    f"source {source.source_id} content bytes are required for digest verification"
                )
            verify_source_bytes(source, payloads[source.source_id])

    element_by_id = {element.element_id: element for element in request.elements}
    balance = {element_id: Fraction(0) for element_id in element_by_id}
    charge_balance = Fraction(0)
    for species in request.species:
        if species.isotope_status is not request.isotope_state.status:
            raise ValueError("species isotope status disagrees with the process isotope state")
        parsed = _formula_inventory(species.formula)
        declared: dict[str, int] = {}
        nuclear_charge = 0
        for amount in species.elements:
            element = element_by_id.get(amount.element_id)
            if element is None:
                raise ValueError(f"species references unknown element {amount.element_id}")
            declared[element.symbol] = amount.multiplicity
            nuclear_charge += element.atomic_number_z * amount.multiplicity
            balance[element.element_id] += species.coefficient * amount.multiplicity
        if declared != parsed:
            raise ValueError("formula and typed element inventory disagree")
        expected_electrons = nuclear_charge - species.net_charge_e
        if species.electron_count is None or species.electron_count != expected_electrons:
            raise ValueError("electron_count disagrees with nuclear charge minus net charge")
        charge_balance += species.coefficient * species.net_charge_e
    if any(value != 0 for value in balance.values()):
        raise ValueError("element inventory is not conserved")
    if charge_balance != 0:
        raise ValueError("whole-species charge is not conserved")
    expected_species = {
        ("SP:H2:GAS", "H2", "gas", "reactant", Fraction(-1)),
        ("SP:O2:GAS", "O2", "gas", "reactant", Fraction(-1, 2)),
        ("SP:H2O:LIQUID", "H2O", "liquid", "product", Fraction(1)),
    }
    observed_species = {
        (item.species_id, item.formula, item.phase, item.role, item.coefficient)
        for item in request.species
    }
    if observed_species != expected_species:
        raise ValueError("species set does not match the bounded 1 mol water benchmark")
    if request.isotope_state.status is not IsotopeStatus.UNRESOLVED:
        raise ValueError("isotope identity cannot be resolved by this contract")
    return PNAValidationReport(
        benchmark_id=request.benchmark_id,
        element_balance=ValidationReceipt(ReceiptStatus.PASS, "exact rational element ledger"),
        charge_balance=ValidationReceipt(ReceiptStatus.PASS, "typed whole-species charge ledger"),
        isotope_identity=ValidationReceipt(ReceiptStatus.UNRESOLVED, "no sample-linked isotope assay"),
        nuclide_balance=ValidationReceipt(ReceiptStatus.NOT_EVALUATED, "nuclides are unresolved"),
        process_boundary=ValidationReceipt(ReceiptStatus.PASS, "digital chemical rearrangement only"),
        provenance_binding=ValidationReceipt(
            ReceiptStatus.PASS,
            (
                "artifact bytes verified; source retrieval authenticated; source body hashes "
                f"explicitly unavailable/unverified for {','.join(hash_unavailable)}"
                if hash_unavailable
                else "artifact and authenticated source bytes verified against SHA-256"
            ),
        ),
        derived_evidence_state=EvidenceState.FRONTIER,
    )
