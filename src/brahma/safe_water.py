"""Receipt-derived, digital-only safe-water request-to-blueprint contract."""

from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal
from enum import Enum
from hashlib import sha256
import json
import re

from .evidence_adapter import (
    AuthenticatedEvidencePackage, EvidencePackageReceipt,
    verify_authenticated_evidence_package, verify_evidence_receipt,
)
from .resources import (
    QuantityKind, QuantityLabel, QuantityStatus, ResourceLedger, ResourceQuantity,
    SystemBoundary,
)
from .schemas import AllowedScope, BrahmaResearchRequest, EvidenceState


_ID = re.compile(r"^[A-Z][A-Z0-9_]*:[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?(?::[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?)*$")
_DIGEST = re.compile(r"(?!0{64})[0-9a-f]{64}")
_REQUEST_INTENT = "Build a digital analytical blueprint for one mole of liquid water"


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
        if self.intent != _REQUEST_INTENT:
            raise ValueError("request intent is outside the closed digital analytical semantics")
        if self.target_name != "water" or self.formula != "H2O" or self.phase != "liquid":
            raise ValueError("safe-water request is closed to liquid H2O")
        for name in ("amount_mol", "temperature_k", "pressure_bar"):
            value = getattr(self, name)
            if not isinstance(value, Decimal) or not value.is_finite() or value <= 0:
                raise ValueError(f"{name} must be a finite positive Decimal")
        if self.amount_mol != Decimal("1"):
            raise ValueError("Phase 1 safe-water contract is bounded to one mole")
        if self.temperature_k != Decimal("298.15") or self.pressure_bar != Decimal("1"):
            raise ValueError("safe-water reference boundary is 298.15 K and 1 bar")
        if not isinstance(self.feedstocks, tuple) or self.feedstocks != ("H2", "O2"):
            raise ValueError("safe-water request requires explicit existing H2 and O2 feedstock")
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
    authority_receipt: EvidencePackageReceipt | None = field(default=None, repr=False)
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
        expected_names = {
            ScaleLevel.PRODUCT: "one mole liquid water analytical target",
            ScaleLevel.SYSTEM: "no physical system",
            ScaleLevel.COMPONENT: "no fabricated device or component",
            ScaleLevel.MATERIAL: "liquid water reference material",
            ScaleLevel.MOLECULAR: "neutral H2O molecular identity",
            ScaleLevel.ELEMENTAL: "hydrogen and oxygen inventory",
            ScaleLevel.ATOMIC: "typed H/O atomic-number identities",
            ScaleLevel.QUANTUM_PHYSICAL_MODEL: "quantum/kinetic/dynamic solver unknown",
        }
        expected_node_id = f"NODE:WAT:{level.value.upper()}:v1"
        if self.node_id != expected_node_id or self.name != expected_names[level]:
            raise ValueError("node identity/name differs from the closed scale semantics")
        if self.parent_id is not None:
            _stable(self.parent_id, "NODE", "parent_id")
        for values, prefix, name in (
            (self.claim_ids, "CLM", "claim_ids"), (self.source_ids, "SRC", "source_ids"),
            (self.assumption_ids, "ASM", "assumption_ids"),
            (self.contradiction_ids, "CTR", "contradiction_ids"),
        ):
            if not isinstance(values, tuple):
                raise TypeError(f"{name} must be an immutable tuple")
            if not values or len(values) != len(set(values)):
                raise ValueError(f"{name} must be nonempty and unique")
            for value in values:
                _stable(value, prefix, name)
        if not _DIGEST.fullmatch(self.adapter_receipt_sha256):
            raise ValueError("adapter receipt must be a nonzero SHA-256 digest")
        if not isinstance(self.authority_receipt, EvidencePackageReceipt):
            raise ValueError("node requires a repository-authenticated evidence receipt")
        verify_evidence_receipt(self.authority_receipt)
        if self.adapter_receipt_sha256 != self.authority_receipt.receipt_sha256:
            raise ValueError("node receipt digest mismatch")
        expected_links = (
            self.authority_receipt.claim_ids, self.authority_receipt.source_ids,
            self.authority_receipt.assumption_ids, self.authority_receipt.contradiction_ids,
        )
        if (tuple(self.claim_ids), tuple(self.source_ids), tuple(self.assumption_ids),
                tuple(self.contradiction_ids)) != expected_links:
            raise ValueError("node links are not authenticated by the evidence receipt")
        if applicability is Applicability.NOT_APPLICABLE and self.name == "UNRESOLVED":
            raise ValueError("NOT_APPLICABLE is distinct from UNKNOWN/UNRESOLVED")
        allowed = {
            ScaleLevel.PRODUCT: Applicability.APPLICABLE,
            ScaleLevel.SYSTEM: Applicability.NOT_APPLICABLE,
            ScaleLevel.COMPONENT: Applicability.NOT_APPLICABLE,
            ScaleLevel.MATERIAL: Applicability.APPLICABLE,
            ScaleLevel.MOLECULAR: Applicability.APPLICABLE,
            ScaleLevel.ELEMENTAL: Applicability.APPLICABLE,
            ScaleLevel.ATOMIC: Applicability.APPLICABLE,
            ScaleLevel.QUANTUM_PHYSICAL_MODEL: Applicability.UNKNOWN,
        }
        if applicability is not allowed[level]:
            raise ValueError("node applicability exceeds the authenticated safe-water package")
        state = EvidenceState.FRONTIER if applicability is Applicability.APPLICABLE else EvidenceState.SPECULATIVE
        prior_state = getattr(self, "evidence_state", state)
        if prior_state is not state:
            raise ValueError("node derived evidence grade was mutated")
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
        verify_evidence_receipt(self.evidence_receipt)
        if not isinstance(self.resource_ledger, ResourceLedger):
            raise TypeError("pathway requires a typed resource ledger")
        self.resource_ledger.__post_init__()
        if self.resource_ledger.evidence_receipt_sha256 != self.evidence_receipt.receipt_sha256:
            raise ValueError("pathway resource and evidence receipts disagree")
        if self.pathway_id != "PATH:WAT:EXISTING_FEEDSTOCK:v1":
            raise ValueError("pathway identity differs from the closed safe-water pathway")
        if not isinstance(self.required_inputs, tuple) or self.required_inputs != ("1 mol H2", "0.5 mol O2"):
            raise ValueError("pathway required_inputs must retain exact one-mole stoichiometry")
        required_blockers = (
            "external source bodies unverified", "isotope/sample state unresolved",
            "minimum electricity/upstream resources unknown", "solver absent",
            "Vishnu rejected; Mahesh digital-only",
        )
        if not isinstance(self.blockers, tuple) or self.blockers != required_blockers:
            raise ValueError("pathway blockers must preserve all bounded unknowns")
        if self.name != "digital analytical endpoint" or self.description != (
            "Stoichiometric/reference accounting only; no kinetics, apparatus, or physical route"
        ):
            raise ValueError("pathway prose is outside the closed digital analytical semantics")
        if not isinstance(self.physical_execution, bool) or self.physical_execution:
            raise ValueError("safe-water pathway is analytical/digital only")
        state = self.evidence_receipt.derived_evidence_state
        prior_state = getattr(self, "evidence_state", state)
        if prior_state is not state:
            raise ValueError("pathway derived evidence grade was mutated")
        object.__setattr__(self, "evidence_state", state)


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
        verify_evidence_receipt(self.evidence_receipt)
        if not isinstance(self.request, SafeWaterRequest):
            raise TypeError("blueprint requires a typed safe-water request")
        self.request.__post_init__()
        if not isinstance(self.decomposition_graph, tuple):
            raise TypeError("decomposition_graph must be an immutable tuple")
        if not isinstance(self.pathways, tuple):
            raise TypeError("pathways must be an immutable tuple")
        if not isinstance(self.resource_ledger, ResourceLedger):
            raise TypeError("blueprint requires a typed resource ledger")
        for node in self.decomposition_graph:
            if not isinstance(node, SafeWaterNode):
                raise TypeError("decomposition_graph contains an untyped node")
            node.__post_init__()
        for pathway in self.pathways:
            if not isinstance(pathway, SafeWaterPathway):
                raise TypeError("pathways contains an untyped pathway")
            pathway.__post_init__()
        self.resource_ledger.__post_init__()
        if len(self.decomposition_graph) != 8 or tuple(n.level for n in self.decomposition_graph) != tuple(ScaleLevel):
            raise ValueError("blueprint requires all eight typed scale nodes in order")
        if self.decomposition_graph[0].parent_id is not None:
            raise ValueError("product root must not have a parent")
        for parent, child in zip(self.decomposition_graph, self.decomposition_graph[1:]):
            if child.parent_id != parent.node_id:
                raise ValueError("each scale node must link to its preceding parent")
        if any(node.authority_receipt is not self.evidence_receipt for node in self.decomposition_graph):
            raise ValueError("every node must share the exact authenticated evidence receipt")
        if len(self.pathways) != 1 or any(
            p.evidence_receipt is not self.evidence_receipt for p in self.pathways
        ):
            raise ValueError("blueprint pathways must bind the same immutable evidence receipt")
        if any(path.resource_ledger is not self.resource_ledger for path in self.pathways):
            raise ValueError("all pathways and blueprint must share the exact resource ledger")
        if any(tuple(q.authorized_source_ids) != self.evidence_receipt.source_ids
                   for q in self.resource_ledger.quantities):
            raise ValueError("resource ledger source identities differ from the evidence receipt")
        required_missing = (
            "immutable external source bodies", "sample isotope composition",
            "minimum electricity and upstream resources", "validated solver",
            "independent Vishnu and Mahesh receipts",
        )
        if not isinstance(self.missing_knowledge, tuple) or self.missing_knowledge != required_missing:
            raise ValueError("unresolved source/isotope/energy/solver knowledge must remain explicit")
        if not _DIGEST.fullmatch(self.provenance_fingerprint):
            raise ValueError("provenance fingerprint must be a nonzero SHA-256 digest")
        if self.vishnu_status != "REJECTED" or self.mahesh_status != "DIGITAL_ONLY":
            raise ValueError("Cycle 51 cannot clear Vishnu or Mahesh")
        if not isinstance(self.physical_execution, bool) or self.physical_execution:
            raise ValueError("blueprint cannot authorize physical execution")
        expected_fingerprint = _blueprint_fingerprint(
            self.request, self.decomposition_graph, self.pathways,
            self.resource_ledger, self.evidence_receipt,
        )
        if self.provenance_fingerprint != expected_fingerprint:
            raise ValueError("blueprint provenance fingerprint does not match canonical content")
        state = self.evidence_receipt.derived_evidence_state
        prior_state = getattr(self, "evidence_state", state)
        if prior_state is not state:
            raise ValueError("blueprint derived evidence grade was mutated")
        object.__setattr__(self, "evidence_state", state)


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
            receipt.contradiction_ids, receipt.receipt_sha256, receipt,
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
                  evidence_receipt_sha256=digest,
                  authorized_source_ids=receipt.source_ids)
    quantities = (
        ResourceQuantity("QTY:WAT:H2_INPUT:v1", QuantityKind.FEEDSTOCK_H2, QuantityStatus.KNOWN, Decimal("1"), "mol", label=QuantityLabel.UNVERIFIED_SOURCE_VALUE, source_ids=receipt.source_ids, **common),
        ResourceQuantity("QTY:WAT:O2_INPUT:v1", QuantityKind.FEEDSTOCK_O2, QuantityStatus.KNOWN, Decimal("0.5"), "mol", label=QuantityLabel.UNVERIFIED_SOURCE_VALUE, source_ids=receipt.source_ids, **common),
        ResourceQuantity("QTY:WAT:INPUT_MASS:v1", QuantityKind.INPUT_MASS, QuantityStatus.KNOWN, Decimal("18.01528"), "g", label=QuantityLabel.MODEL_OUTPUT, **common),
        ResourceQuantity("QTY:WAT:WATER_MASS:v1", QuantityKind.PRODUCT_MASS, QuantityStatus.KNOWN, Decimal("18.0153"), "g", label=QuantityLabel.MODEL_OUTPUT, **common),
        ResourceQuantity("QTY:WAT:MASS_RESIDUAL:v1", QuantityKind.ROUNDING_RESIDUAL, QuantityStatus.KNOWN, Decimal("0.00002"), "g", label=QuantityLabel.MODEL_OUTPUT, **common),
        ResourceQuantity("QTY:WAT:DELTA_H:v1", QuantityKind.REACTION_ENTHALPY, QuantityStatus.KNOWN, Decimal("-285.830"), "kJ per 1 mol reaction extent", label=QuantityLabel.UNVERIFIED_SOURCE_VALUE, source_ids=receipt.source_ids, **common),
        ResourceQuantity("QTY:WAT:HEAT_SURROUNDINGS:v1", QuantityKind.HEAT_TO_SURROUNDINGS, QuantityStatus.KNOWN, Decimal("285.830"), "kJ per 1 mol reaction extent", label=QuantityLabel.MODEL_OUTPUT, **common),
        ResourceQuantity("QTY:WAT:SOURCE_UNCERTAINTY:v1", QuantityKind.SOURCE_UNCERTAINTY, QuantityStatus.KNOWN, Decimal("0.040"), "kJ/mol", label=QuantityLabel.UNVERIFIED_SOURCE_VALUE, source_ids=receipt.source_ids, **common),
        ResourceQuantity("QTY:WAT:MIN_ELECTRICITY:v1", QuantityKind.MINIMUM_ELECTRICITY, QuantityStatus.UNKNOWN, None, "kJ", boundary.boundary_id, QuantityLabel.SPECULATION, "not established; unknown is not zero", "reject null-to-zero or enthalpy substitution", authorized_source_ids=receipt.source_ids, evidence_receipt_sha256=digest),
        ResourceQuantity("QTY:WAT:UPSTREAM_ENERGY:v1", QuantityKind.UPSTREAM_ENERGY, QuantityStatus.UNKNOWN, None, "kJ", boundary.boundary_id, QuantityLabel.SPECULATION, "not established; unknown is not zero", "reject null-to-zero or enthalpy substitution", authorized_source_ids=receipt.source_ids, evidence_receipt_sha256=digest),
    )
    return ResourceLedger("LEDGER:WAT:RESOURCE:v1", boundary, quantities, digest)


class SafeWaterBrahmaEngine:
    def __init__(self, *, code_revision: str) -> None:
        if not isinstance(code_revision, str) or code_revision in ("", "unknown") or not re.fullmatch(r"[0-9a-f]{40}", code_revision):
            raise ValueError("code_revision must be an exact Git commit SHA")
        self.code_revision = code_revision

    def _plan_evidence(
        self, request: SafeWaterRequest, receipt: EvidencePackageReceipt
    ) -> SafeWaterBlueprint:
        request.__post_init__()
        if not isinstance(receipt, EvidencePackageReceipt):
            raise TypeError("safe-water blueprint requires a validator-issued evidence receipt")
        verify_evidence_receipt(receipt)
        if self.code_revision != receipt.code_revision:
            raise ValueError("engine code revision differs from repository-authenticated receipt")
        ledger = _resources(receipt)
        pathway = SafeWaterPathway(
            "PATH:WAT:EXISTING_FEEDSTOCK:v1", "digital analytical endpoint",
            "Stoichiometric/reference accounting only; no kinetics, apparatus, or physical route",
            receipt, ledger, ("1 mol H2", "0.5 mol O2"),
            ("external source bodies unverified", "isotope/sample state unresolved",
             "minimum electricity/upstream resources unknown", "solver absent",
             "Vishnu rejected; Mahesh digital-only"),
        )
        graph = _graph(receipt)
        pathways = (pathway,)
        fingerprint = _blueprint_fingerprint(request, graph, pathways, ledger, receipt)
        return SafeWaterBlueprint(
            request, graph, pathways, ledger, receipt,
            ("immutable external source bodies", "sample isotope composition",
             "minimum electricity and upstream resources", "validated solver",
             "independent Vishnu and Mahesh receipts"), fingerprint,
        )

    def plan(
        self, request: SafeWaterRequest, receipt: EvidencePackageReceipt
    ) -> SafeWaterBlueprint:
        """Reject the former optional-authentication production bypass."""

        raise ValueError("production safe-water planning requires authenticated evidence")

    def plan_unverified(
        self, request: SafeWaterRequest, receipt: EvidencePackageReceipt
    ) -> SafeWaterBlueprint:
        """Build a digital-only analytical fixture with no remote-auth claim."""

        return self._plan_evidence(request, receipt)

    def plan_authenticated(
        self,
        request: SafeWaterRequest,
        package: AuthenticatedEvidencePackage,
    ) -> SafeWaterBlueprint:
        """Production evidence path; requires controller-consumed native evidence."""

        verify_authenticated_evidence_package(package)
        return self._plan_evidence(request, package.evidence)


def _blueprint_fingerprint(request, graph, pathways, ledger, receipt) -> str:
    payload = {
        "request": {"request_id": request.request_id, "intent": request.intent,
                    "target_name": request.target_name, "formula": request.formula,
                    "phase": request.phase, "amount_mol": str(request.amount_mol),
                    "temperature_k": str(request.temperature_k),
                    "pressure_bar": str(request.pressure_bar), "feedstocks": request.feedstocks,
                    "isotope_status": request.isotope_status, "physical_execution": request.physical_execution},
        "graph": [{"node_id": n.node_id, "level": n.level.value, "name": n.name,
                   "applicability": n.applicability.value, "parent_id": n.parent_id,
                   "claim_ids": n.claim_ids, "source_ids": n.source_ids,
                   "assumption_ids": n.assumption_ids, "contradiction_ids": n.contradiction_ids,
                   "adapter_receipt_sha256": n.adapter_receipt_sha256,
                   "authority_receipt_sha256": n.authority_receipt.receipt_sha256,
                   "evidence_state": n.evidence_state.value} for n in graph],
        "pathways": [{"pathway_id": p.pathway_id, "name": p.name,
                      "description": p.description, "required_inputs": p.required_inputs,
                      "blockers": p.blockers, "physical_execution": p.physical_execution,
                      "evidence_state": p.evidence_state.value,
                      "evidence_receipt_sha256": p.evidence_receipt.receipt_sha256,
                      "ledger_id": p.resource_ledger.ledger_id,
                      "ledger_receipt_sha256": p.resource_ledger.evidence_receipt_sha256}
                     for p in pathways],
        "ledger": {"ledger_id": ledger.ledger_id,
                   "evidence_receipt_sha256": ledger.evidence_receipt_sha256,
                   "boundary": {"boundary_id": ledger.boundary.boundary_id,
                                "description": ledger.boundary.description,
                                "included": ledger.boundary.included,
                                "excluded": ledger.boundary.excluded,
                                "physical_device_present": ledger.boundary.physical_device_present},
                   "quantities": [{"quantity_id": q.quantity_id, "kind": q.kind.value,
                                   "status": q.status.value, "value": None if q.value is None else str(q.value),
                                   "unit": q.unit, "boundary_id": q.boundary_id,
                                   "label": q.label.value, "uncertainty": q.uncertainty,
                                   "falsifier": q.falsifier, "source_ids": q.source_ids,
                                   "authorized_source_ids": q.authorized_source_ids,
                                   "evidence_receipt_sha256": q.evidence_receipt_sha256,
                                   "measurement_run_receipt_sha256": q.measurement_run_receipt_sha256}
                                  for q in ledger.quantities]},
        "authority": {
            "repository": receipt.repository,
            "canonical_repository_origin": receipt.canonical_repository_origin,
            "operations_authority_commit": receipt.operations_authority_commit,
            "authorized_basis_revision": receipt.authorized_basis_revision,
            "manifest_path": receipt.manifest_path,
            "manifest_revision": receipt.manifest_revision,
            "manifest_blob": receipt.manifest_blob,
            "manifest_sha256": receipt.manifest_sha256,
            "package_id": receipt.package_id, "package_path": receipt.package_path,
            "package_blob": receipt.package_blob, "package_sha256": receipt.package_sha256,
            "source_revision": receipt.source_revision, "code_revision": receipt.code_revision,
            "code_blobs": receipt.code_blobs, "claim_ids": receipt.claim_ids,
            "source_ids": receipt.source_ids, "assumption_ids": receipt.assumption_ids,
            "contradiction_ids": receipt.contradiction_ids,
            "pna_benchmark_id": receipt.pna_benchmark_id,
            "pna_source_binding_ids": receipt.pna_source_binding_ids,
            "derived_evidence_state": receipt.derived_evidence_state.value,
            "source_body_limit": receipt.source_body_limit,
            "receipt_sha256": receipt.receipt_sha256,
        },
        "blueprint_policy": {
            "missing_knowledge": (
                "immutable external source bodies", "sample isotope composition",
                "minimum electricity and upstream resources", "validated solver",
                "independent Vishnu and Mahesh receipts",
            ),
            "vishnu_status": "REJECTED", "mahesh_status": "DIGITAL_ONLY",
            "physical_execution": False, "evidence_state": "FRONTIER",
        },
    }
    return sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
