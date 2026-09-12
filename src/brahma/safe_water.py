"""Receipt-derived, digital-only safe-water request-to-blueprint contract."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from enum import Enum
import re

from .evidence_adapter import EvidencePackageReceipt
from .provenance import build_provenance_fingerprint
from .resources import (
    QuantityKind, QuantityLabel, QuantityStatus, ResourceLedger, ResourceQuantity,
    SystemBoundary,
)
from .schemas import AllowedScope, BrahmaResearchRequest, EvidenceState


_ID = re.compile(r"^[A-Z][A-Z0-9_]*:[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?(?::[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?)*$")
_DIGEST = re.compile(r"(?!0{64})[0-9a-f]{64}")


class ScaleLevel(str, Enum):
    PRODUCT = "product"
    SYSTEM = "system"
    COMPONENT = "component"
    MATERIAL = "material"
    MOLECULAR = "molecular"
    ELEMENTAL = "elemental"
    ATOMIC = "atomic"
    QUANTUM_PHYSICAL_MODEL = "quantum_physical_model"


class Applicability(str, Enum):
    APPLICABLE = "APPLICABLE"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    UNKNOWN = "UNKNOWN"


def _stable(value: str, prefix: str, name: str) -> str:
    if not isinstance(value, str) or not value.startswith(prefix + ":") or not _ID.fullmatch(value):
        raise ValueError(f"{name} must be a stable {prefix}:... identifier")
    return value


@dataclass(frozen=True)
class SafeWaterRequest:
    request_id: str
    intent: str = "Build a digital analytical blueprint for one mole of liquid water"
    target_name: str = "water"
    formula: str = "H2O"
    phase: str = "liquid"
    amount_mol: Decimal = Decimal("1")
    temperature_k: Decimal = Decimal("298.15")
    pressure_bar: Decimal = Decimal("1")
    feedstocks: tuple[str, ...] = ("H2", "O2")
    isotope_status: str = "UNRESOLVED"
    physical_execution: bool = False

    def __post_init__(self) -> None:
        _stable(self.request_id, "REQ", "request_id")
        if not isinstance(self.intent, str) or not self.intent.strip():
            raise ValueError("intent must be nonblank")
        if self.target_name.lower() != "water" or self.formula != "H2O" or self.phase != "liquid":
            raise ValueError("safe-water request is closed to liquid H2O")
        for name in ("amount_mol", "temperature_k", "pressure_bar"):
            value = getattr(self, name)
            if not isinstance(value, Decimal) or not value.is_finite() or value <= 0:
                raise ValueError(f"{name} must be a finite positive Decimal")
        if self.amount_mol != Decimal("1"):
            raise ValueError("Phase 1 safe-water contract is bounded to one mole")
        if self.temperature_k != Decimal("298.15") or self.pressure_bar != Decimal("1"):
            raise ValueError("safe-water reference boundary is 298.15 K and 1 bar")
        if tuple(self.feedstocks) != ("H2", "O2"):
            raise ValueError("safe-water request requires explicit existing H2 and O2 feedstock")
        object.__setattr__(self, "feedstocks", tuple(self.feedstocks))
        if self.isotope_status != "UNRESOLVED":
            raise ValueError("isotope/sample identity remains UNRESOLVED")
        if not isinstance(self.physical_execution, bool) or self.physical_execution:
            raise ValueError("safe-water request is digital-only; physical execution is forbidden")

    def as_generic(self) -> BrahmaResearchRequest:
        return BrahmaResearchRequest(
            self.intent,
            self.target_name,
            {"formula": self.formula, "phase": self.phase, "amount_mol": self.amount_mol,
             "isotope_status": self.isotope_status},
            {"temperature_k": self.temperature_k, "pressure_bar": self.pressure_bar,
             "feedstocks": self.feedstocks, "physical_execution": False},
            AllowedScope.SAFE_LEGAL_NONWEAPON_NONHUMAN,
        )


@dataclass(frozen=True)
class SafeWaterNode:
    node_id: str
    level: ScaleLevel | str
    name: str
    applicability: Applicability | str
    parent_id: str | None
    claim_ids: tuple[str, ...]
    source_ids: tuple[str, ...]
    assumption_ids: tuple[str, ...]
    contradiction_ids: tuple[str, ...]
    adapter_receipt_sha256: str
    evidence_state: EvidenceState = field(init=False)

    def __post_init__(self) -> None:
        _stable(self.node_id, "NODE", "node_id")
        try:
            level = self.level if isinstance(self.level, ScaleLevel) else ScaleLevel(self.level)
            applicability = self.applicability if isinstance(self.applicability, Applicability) else Applicability(self.applicability)
        except (TypeError, ValueError) as exc:
            raise ValueError("node level and applicability must be typed") from exc
        object.__setattr__(self, "level", level)
        object.__setattr__(self, "applicability", applicability)
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("node name must be nonblank")
        if self.parent_id is not None:
            _stable(self.parent_id, "NODE", "parent_id")
        for values, prefix, name in (
            (self.claim_ids, "CLM", "claim_ids"), (self.source_ids, "SRC", "source_ids"),
            (self.assumption_ids, "ASM", "assumption_ids"),
            (self.contradiction_ids, "CTR", "contradiction_ids"),
        ):
            if not values or len(values) != len(set(values)):
                raise ValueError(f"{name} must be nonempty and unique")
            for value in values:
                _stable(value, prefix, name)
        if not _DIGEST.fullmatch(self.adapter_receipt_sha256):
            raise ValueError("adapter receipt must be a nonzero SHA-256 digest")
        if applicability is Applicability.NOT_APPLICABLE and self.name == "UNRESOLVED":
            raise ValueError("NOT_APPLICABLE is distinct from UNKNOWN/UNRESOLVED")
        state = EvidenceState.FRONTIER if applicability is Applicability.APPLICABLE else EvidenceState.SPECULATIVE
        object.__setattr__(self, "evidence_state", state)


@dataclass(frozen=True)
class SafeWaterPathway:
    pathway_id: str
    name: str
    description: str
    evidence_receipt: EvidencePackageReceipt
    resource_ledger: ResourceLedger
    required_inputs: tuple[str, ...]
    blockers: tuple[str, ...]
    physical_execution: bool = False
    evidence_state: EvidenceState = field(init=False)

    def __post_init__(self) -> None:
        _stable(self.pathway_id, "PATH", "pathway_id")
        if not isinstance(self.evidence_receipt, EvidencePackageReceipt):
            raise TypeError("pathway requires a validator-issued evidence receipt")
        if not isinstance(self.resource_ledger, ResourceLedger):
            raise TypeError("pathway requires a typed resource ledger")
        self.resource_ledger.__post_init__()
        if self.resource_ledger.evidence_receipt_sha256 != self.evidence_receipt.receipt_sha256:
            raise ValueError("pathway resource and evidence receipts disagree")
        if not self.required_inputs or not self.blockers:
            raise ValueError("pathway must retain required inputs and blockers")
        if self.physical_execution:
            raise ValueError("safe-water pathway is analytical/digital only")
        object.__setattr__(self, "evidence_state", self.evidence_receipt.derived_evidence_state)


@dataclass(frozen=True)
class SafeWaterBlueprint:
    request: SafeWaterRequest
    decomposition_graph: tuple[SafeWaterNode, ...]
    pathways: tuple[SafeWaterPathway, ...]
    resource_ledger: ResourceLedger
    evidence_receipt: EvidencePackageReceipt
    missing_knowledge: tuple[str, ...]
    provenance_fingerprint: str
    vishnu_status: str = "REJECTED"
    mahesh_status: str = "DIGITAL_ONLY"
    physical_execution: bool = False
    evidence_state: EvidenceState = field(init=False)

    def __post_init__(self) -> None:
        if not isinstance(self.evidence_receipt, EvidencePackageReceipt):
            raise TypeError("blueprint requires a validator-issued evidence receipt")
        if len(self.decomposition_graph) != 8 or tuple(n.level for n in self.decomposition_graph) != tuple(ScaleLevel):
            raise ValueError("blueprint requires all eight typed scale nodes in order")
        if self.decomposition_graph[0].parent_id is not None:
            raise ValueError("product root must not have a parent")
        for parent, child in zip(self.decomposition_graph, self.decomposition_graph[1:]):
            if child.parent_id != parent.node_id:
                raise ValueError("each scale node must link to its preceding parent")
        if not self.pathways or any(p.evidence_receipt is not self.evidence_receipt for p in self.pathways):
            raise ValueError("blueprint pathways must bind the same immutable evidence receipt")
        if self.resource_ledger is not self.pathways[0].resource_ledger:
            raise ValueError("blueprint and pathway must share the exact resource ledger")
        if not self.missing_knowledge:
            raise ValueError("unresolved source/isotope/energy/solver knowledge must remain explicit")
        if not _DIGEST.fullmatch(self.provenance_fingerprint):
            raise ValueError("provenance fingerprint must be a nonzero SHA-256 digest")
        if self.vishnu_status != "REJECTED" or self.mahesh_status != "DIGITAL_ONLY":
            raise ValueError("Cycle 51 cannot clear Vishnu or Mahesh")
        if self.physical_execution:
            raise ValueError("blueprint cannot authorize physical execution")
        object.__setattr__(self, "evidence_state", self.evidence_receipt.derived_evidence_state)


def _graph(receipt: EvidencePackageReceipt) -> tuple[SafeWaterNode, ...]:
    records = (
        (ScaleLevel.PRODUCT, "one mole liquid water analytical target", Applicability.APPLICABLE),
        (ScaleLevel.SYSTEM, "no physical system", Applicability.NOT_APPLICABLE),
        (ScaleLevel.COMPONENT, "no fabricated device or component", Applicability.NOT_APPLICABLE),
        (ScaleLevel.MATERIAL, "liquid water reference material", Applicability.APPLICABLE),
        (ScaleLevel.MOLECULAR, "neutral H2O molecular identity", Applicability.APPLICABLE),
        (ScaleLevel.ELEMENTAL, "hydrogen and oxygen inventory", Applicability.APPLICABLE),
        (ScaleLevel.ATOMIC, "typed H/O atomic-number identities", Applicability.APPLICABLE),
        (ScaleLevel.QUANTUM_PHYSICAL_MODEL, "quantum/kinetic/dynamic solver unknown", Applicability.UNKNOWN),
    )
    nodes = []
    parent = None
    for level, name, applicability in records:
        node = SafeWaterNode(
            f"NODE:WAT:{level.value.upper()}:v1", level, name, applicability, parent,
            receipt.claim_ids, receipt.source_ids, receipt.assumption_ids,
            receipt.contradiction_ids, receipt.receipt_sha256,
        )
        nodes.append(node)
        parent = node.node_id
    return tuple(nodes)


def _resources(receipt: EvidencePackageReceipt) -> ResourceLedger:
    boundary = SystemBoundary(
        "BOUNDARY:WAT:ANALYTICAL:v1",
        "One-mole endpoint at 298.15 K and 1 bar from existing H2/O2",
        ("stoichiometric feedstock", "rounded molar masses", "reaction enthalpy"),
        ("equipment", "kinetics", "yield", "efficiency", "upstream production"),
    )
    digest = receipt.receipt_sha256
    common = dict(boundary_id=boundary.boundary_id,
                  uncertainty="preserved explicitly; no new measurement",
                  falsifier="reject on unit, boundary, arithmetic, source, or receipt mismatch",
                  evidence_receipt_sha256=digest)
    quantities = (
        ResourceQuantity("QTY:WAT:H2_INPUT:v1", QuantityKind.FEEDSTOCK_H2, QuantityStatus.KNOWN, Decimal("1"), "mol", label=QuantityLabel.SOURCE_TRANSCRIPTION, source_ids=receipt.source_ids, **common),
        ResourceQuantity("QTY:WAT:O2_INPUT:v1", QuantityKind.FEEDSTOCK_O2, QuantityStatus.KNOWN, Decimal("0.5"), "mol", label=QuantityLabel.SOURCE_TRANSCRIPTION, source_ids=receipt.source_ids, **common),
        ResourceQuantity("QTY:WAT:INPUT_MASS:v1", QuantityKind.INPUT_MASS, QuantityStatus.KNOWN, Decimal("18.01528"), "g", label=QuantityLabel.MODEL_OUTPUT, **common),
        ResourceQuantity("QTY:WAT:WATER_MASS:v1", QuantityKind.PRODUCT_MASS, QuantityStatus.KNOWN, Decimal("18.0153"), "g", label=QuantityLabel.MODEL_OUTPUT, **common),
        ResourceQuantity("QTY:WAT:MASS_RESIDUAL:v1", QuantityKind.ROUNDING_RESIDUAL, QuantityStatus.KNOWN, Decimal("0.00002"), "g", label=QuantityLabel.MODEL_OUTPUT, **common),
        ResourceQuantity("QTY:WAT:DELTA_H:v1", QuantityKind.REACTION_ENTHALPY, QuantityStatus.KNOWN, Decimal("-285.830"), "kJ per 1 mol reaction extent", label=QuantityLabel.SOURCE_TRANSCRIPTION, source_ids=receipt.source_ids, **common),
        ResourceQuantity("QTY:WAT:HEAT_SURROUNDINGS:v1", QuantityKind.HEAT_TO_SURROUNDINGS, QuantityStatus.KNOWN, Decimal("285.830"), "kJ per 1 mol reaction extent", label=QuantityLabel.MODEL_OUTPUT, **common),
        ResourceQuantity("QTY:WAT:SOURCE_UNCERTAINTY:v1", QuantityKind.SOURCE_UNCERTAINTY, QuantityStatus.KNOWN, Decimal("0.040"), "kJ/mol", label=QuantityLabel.SOURCE_TRANSCRIPTION, source_ids=receipt.source_ids, **common),
        ResourceQuantity("QTY:WAT:MIN_ELECTRICITY:v1", QuantityKind.MINIMUM_ELECTRICITY, QuantityStatus.UNKNOWN, None, "kJ", boundary.boundary_id, QuantityLabel.SPECULATION, "not established; unknown is not zero", "reject null-to-zero or enthalpy substitution", evidence_receipt_sha256=digest),
        ResourceQuantity("QTY:WAT:UPSTREAM_ENERGY:v1", QuantityKind.UPSTREAM_ENERGY, QuantityStatus.UNKNOWN, None, "kJ", boundary.boundary_id, QuantityLabel.SPECULATION, "not established; unknown is not zero", "reject null-to-zero or enthalpy substitution", evidence_receipt_sha256=digest),
    )
    return ResourceLedger("LEDGER:WAT:RESOURCE:v1", boundary, quantities, digest)


class SafeWaterBrahmaEngine:
    def __init__(self, *, code_revision: str) -> None:
        if not isinstance(code_revision, str) or code_revision in ("", "unknown") or not re.fullmatch(r"[0-9a-f]{40}", code_revision):
            raise ValueError("code_revision must be an exact Git commit SHA")
        self.code_revision = code_revision

    def plan(self, request: SafeWaterRequest, receipt: EvidencePackageReceipt) -> SafeWaterBlueprint:
        request.__post_init__()
        if not isinstance(receipt, EvidencePackageReceipt):
            raise TypeError("safe-water blueprint requires a validator-issued evidence receipt")
        ledger = _resources(receipt)
        pathway = SafeWaterPathway(
            "PATH:WAT:EXISTING_FEEDSTOCK:v1", "digital analytical endpoint",
            "Stoichiometric/reference accounting only; no kinetics, apparatus, or physical route",
            receipt, ledger, ("1 mol H2", "0.5 mol O2"),
            ("external source bodies unverified", "isotope/sample state unresolved",
             "minimum electricity/upstream resources unknown", "solver absent",
             "Vishnu rejected; Mahesh digital-only"),
        )
        generic = request.as_generic()
        fingerprint = build_provenance_fingerprint(
            generic, code_revision=self.code_revision,
            inputs={"request_id": request.request_id, "evidence_receipt": receipt.receipt_sha256,
                    "resource_ledger": ledger.ledger_id},
        )
        return SafeWaterBlueprint(
            request, _graph(receipt), (pathway,), ledger, receipt,
            ("immutable external source bodies", "sample isotope composition",
             "minimum electricity and upstream resources", "validated solver",
             "independent Vishnu and Mahesh receipts"), fingerprint,
        )
