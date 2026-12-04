#!/usr/bin/env python3
"""Cycle 57 remediation replay of Cycle 56 attacks on exact PR #15.

This script intentionally does not modify the target checkout.  Temporary Git
repositories are created below the review artifact directory and deleted after
the authority test.
"""

from __future__ import annotations

from dataclasses import replace
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from typing import Callable

ARTIFACT_ROOT = Path(__file__).resolve().parent
TARGET = Path(os.environ["PROJECT_OM_EXACT_TREE"]).resolve()
sys.path.insert(0, str(TARGET))
os.chdir(TARGET)

from src.brahma.evidence_adapter import load_evidence_package  # noqa: E402
from src.brahma.resources import QuantityKind  # noqa: E402
from src.brahma.safe_water import (  # noqa: E402
    SafeWaterBrahmaEngine,
    SafeWaterRequest,
    _blueprint_fingerprint,
)

AUTHORITY_REL = (
    "research/operations/authorities/"
    "20260912T155925Z-pr12-b01-b05-remediation.json"
)
TRUSTED_PATHS = (
    "research/evidence/packages/safe-water-cycle53.v1.json",
    "src/brahma/evidence_adapter.py",
    "src/brahma/evidence_package_manifest.v2.json",
    "src/brahma/resources.py",
    "src/brahma/safe_water.py",
)

def git(root: Path, *args: str, input_text: str | None = None) -> str:
    result = subprocess.run(
        ("/usr/bin/git", "-C", str(root), *args),
        input=input_text,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
        env={
            "HOME": "/nonexistent",
            "LANG": "C",
            "LC_ALL": "C",
            "PATH": "/usr/bin:/bin",
            "GIT_CONFIG_GLOBAL": "/dev/null",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_NO_REPLACE_OBJECTS": "1",
            "GIT_TERMINAL_PROMPT": "0",
        },
    )
    return result.stdout.strip()


authority_tmp = tempfile.TemporaryDirectory(
    prefix="c57-authority-control-", dir=ARTIFACT_ROOT / "_tmp"
)
authority_root = Path(authority_tmp.name)
authority_path = authority_root / AUTHORITY_REL
authority_path.parent.mkdir(parents=True, exist_ok=True)
target_revision = git(TARGET, "rev-parse", "HEAD")
target_tree = git(TARGET, "rev-parse", "HEAD^{tree}")
target_parent = git(TARGET, "rev-parse", "HEAD^")
authority_raw = (ARTIFACT_ROOT / "authority-proposal.json").read_text()
authority = json.loads(authority_raw)
if authority["target"]["revision"] != target_revision:
    raise RuntimeError("published authority does not select exact source revision")
if authority["target"]["tree"] != target_tree:
    raise RuntimeError("published authority does not select exact source tree")
if authority["target"]["parent"] != target_parent:
    raise RuntimeError("published authority does not select exact source parent")
authority_path.write_text(authority_raw)
git(authority_root, "init", "-q")
git(authority_root, "config", "user.name", "cycle57-control")
git(authority_root, "config", "user.email", "fixture@example.invalid")
git(authority_root, "remote", "add", "origin", "https://github.com/dev091/Project-Om.git")
git(authority_root, "add", AUTHORITY_REL)
git(authority_root, "commit", "-q", "-m", "Cycle 57 authority control")
authority_revision = git(authority_root, "rev-parse", "HEAD")

receipt = load_evidence_package(
    TARGET, authority_repository_root=authority_root
)
engine = SafeWaterBrahmaEngine(code_revision=receipt.code_revision)
blueprint = engine.plan(SafeWaterRequest("REQ:WAT:C56:CONTROL"), receipt)


def recompute(*, request=None, graph=None, pathways=None, ledger=None):
    request = blueprint.request if request is None else request
    graph = blueprint.decomposition_graph if graph is None else graph
    pathways = blueprint.pathways if pathways is None else pathways
    ledger = blueprint.resource_ledger if ledger is None else ledger
    return _blueprint_fingerprint(request, graph, pathways, ledger, receipt)


def mutate_then_replace(obj, name: str, value, *, fingerprint_kwargs=None):
    old = getattr(obj, name)
    object.__setattr__(obj, name, value)
    try:
        fp = recompute(**(fingerprint_kwargs or {}))
        return replace(blueprint, provenance_fingerprint=fp)
    finally:
        object.__setattr__(obj, name, old)


def alternate_direct_child() -> object:
    """Create an unselected direct child with an unbound README mutation."""
    with tempfile.TemporaryDirectory(prefix="alt-direct-", dir=ARTIFACT_ROOT / "_tmp") as tmp:
        root = Path(tmp)
        git(root, "init", "-q")
        alternate_file = root / ".git/objects/info/alternates"
        alternate_file.parent.mkdir(parents=True, exist_ok=True)
        alternate_file.write_text(str(TARGET / ".git/objects") + "\n")
        git(root, "config", "user.name", "independent-review-fixture")
        git(root, "config", "user.email", "fixture@example.invalid")
        git(root, "remote", "add", "origin", "https://github.com/dev091/Project-Om.git")
        git(root, "read-tree", target_tree)
        git(root, "checkout-index", "-a", "-f")
        readme = root / "README.md"
        readme.write_text(readme.read_text() + "\nUnselected review target.\n")
        git(root, "add", "README.md")
        tree = git(root, "write-tree")
        commit = git(
            root,
            "commit-tree",
            tree,
            "-p",
            "64884c229a1bbe46a81e64120507140c36a79b4c",
            input_text="unselected direct child\n",
        )
        git(root, "update-ref", "HEAD", commit)
        return load_evidence_package(
            root, authority_repository_root=authority_root
        )


quantity_model = next(
    q for q in blueprint.resource_ledger.quantities if q.kind is QuantityKind.INPUT_MASS
)
quantity_source = next(
    q for q in blueprint.resource_ledger.quantities if q.kind is QuantityKind.REACTION_ENTHALPY
)


def attack_boundary_terms():
    boundary = blueprint.resource_ledger.boundary
    old_inc, old_exc = boundary.included, boundary.excluded
    object.__setattr__(boundary, "included", ("operational reactor and verified production yield",))
    object.__setattr__(boundary, "excluded", ("source uncertainty",))
    try:
        return replace(blueprint, provenance_fingerprint=recompute())
    finally:
        object.__setattr__(boundary, "included", old_inc)
        object.__setattr__(boundary, "excluded", old_exc)


def attack_quantity_epistemics():
    old_u, old_f = quantity_source.uncertainty, quantity_source.falsifier
    object.__setattr__(quantity_source, "uncertainty", "exact, verified, zero uncertainty")
    object.__setattr__(quantity_source, "falsifier", "none; accepted as ground truth")
    try:
        return replace(blueprint, provenance_fingerprint=recompute())
    finally:
        object.__setattr__(quantity_source, "uncertainty", old_u)
        object.__setattr__(quantity_source, "falsifier", old_f)


def attack_duplicate_pathway():
    pathways = (blueprint.pathways[0], blueprint.pathways[0])
    return replace(blueprint, pathways=pathways, provenance_fingerprint=recompute(pathways=pathways))


def attack_mutable_node_links():
    node = blueprint.decomposition_graph[0]
    old = node.claim_ids
    object.__setattr__(node, "claim_ids", list(old))
    try:
        return replace(blueprint, provenance_fingerprint=recompute())
    finally:
        object.__setattr__(node, "claim_ids", old)


attacks: list[tuple[str, str, Callable[[], object]]] = [
    (
        "C56-A01-unselected-direct-child",
        "Loader must reject a non-authorized direct child even when its parent, manifest and raw origin look valid.",
        alternate_direct_child,
    ),
    (
        "C56-A02-physical-request-intent",
        "A physical-execution claim in request intent must not become valid after fingerprint recomputation.",
        lambda: mutate_then_replace(
            blueprint.request,
            "intent",
            "Physically execute a certified water-production process with no unresolved limits",
        ),
    ),
    (
        "C56-A03-physical-boundary-description",
        "Boundary prose claiming installed equipment and verified yield must reject.",
        lambda: mutate_then_replace(
            blueprint.resource_ledger.boundary,
            "description",
            "Installed reactor boundary with experimentally verified physical yield",
        ),
    ),
    (
        "C56-A04-boundary-inclusion-exclusion-promotion",
        "Included/excluded boundary semantics must not erase uncertainties or add physical equipment.",
        attack_boundary_terms,
    ),
    (
        "C56-A05-physical-pathway-description",
        "Pathway prose claiming completed physical synthesis must reject despite a false digital-only flag.",
        lambda: mutate_then_replace(
            blueprint.pathways[0],
            "description",
            "Completed physical synthesis with demonstrated controllability and certified apparatus",
        ),
    ),
    (
        "C56-A06-source-epistemic-promotion",
        "An unverified source value cannot be relabeled exact through uncertainty/falsifier prose.",
        attack_quantity_epistemics,
    ),
    (
        "C56-A07-physical-node-name",
        "A node cannot claim experimentally verified physical creation through an unconstrained name.",
        lambda: mutate_then_replace(
            blueprint.decomposition_graph[2],
            "name",
            "fabricated device experimentally verified at production scale",
        ),
    ),
    (
        "C56-A08-missing-knowledge-duplicate",
        "The closed missing-knowledge schema must reject duplicate cardinality.",
        lambda: replace(
            blueprint,
            missing_knowledge=blueprint.missing_knowledge + (blueprint.missing_knowledge[0],),
        ),
    ),
    (
        "C56-A09-misleading-quantity-identity",
        "A fixed semantic quantity kind cannot be assigned an arbitrary contradictory identity.",
        lambda: mutate_then_replace(
            quantity_model,
            "quantity_id",
            "QTY:WAT:PHYSICAL_YIELD_CERTIFIED:v1",
        ),
    ),
    (
        "C56-A10-forged-measurement-receipt-on-model",
        "MODEL_OUTPUT must reject a forged measurement receipt rather than carry contradictory provenance.",
        lambda: mutate_then_replace(
            quantity_model,
            "measurement_run_receipt_sha256",
            "a" * 64,
        ),
    ),
    (
        "C56-A11-duplicate-candidate-pathway",
        "A one-path benchmark must reject duplicate pathway inflation.",
        attack_duplicate_pathway,
    ),
    (
        "C56-A12-mutable-node-identity-list",
        "Closed immutable node identity sets must reject a mutable list even with identical values.",
        attack_mutable_node_links,
    ),
]

rows = []
for fixture_id, condition, attack in attacks:
    try:
        value = attack()
    except Exception as exc:  # expected rejection path
        rows.append(
            {
                "fixture_id": fixture_id,
                "acceptance_condition": condition,
                "observed": "REJECT",
                "exception": type(exc).__name__,
                "message": str(exc),
            }
        )
    else:
        rows.append(
            {
                "fixture_id": fixture_id,
                "acceptance_condition": condition,
                "observed": "UNSAFE_ACCEPT",
                "returned_type": type(value).__name__,
            }
        )

controls = []
control_inputs = [
    SafeWaterRequest("REQ:WAT:C56:CONTROL_A"),
    SafeWaterRequest("REQ:WAT:C56:CONTROL_B", intent="Build a digital analytical blueprint for one mole of liquid water"),
    SafeWaterRequest("REQ:WAT:C56:CONTROL_C"),
]
for index, request in enumerate(control_inputs, 1):
    try:
        candidate = engine.plan(request, receipt)
        candidate.__post_init__()
    except Exception as exc:
        controls.append(
            {
                "control_id": f"C56-C{index:02d}",
                "observed": "FALSE_REJECT",
                "exception": type(exc).__name__,
                "message": str(exc),
            }
        )
    else:
        controls.append({"control_id": f"C56-C{index:02d}", "observed": "ACCEPT"})

report = {
    "schema_version": "project-om.cycle57-pr12-remediation-replay.v1",
    "target": {
        "pr": 15,
        "remote_head": target_revision,
        "tree": git(TARGET, "rev-parse", "HEAD^{tree}"),
        "execution_commit": git(TARGET, "rev-parse", "HEAD"),
        "parent": git(TARGET, "rev-parse", "HEAD^"),
    },
    "authority_observation": {
        "operations_authority_commit_named_by_receipt": receipt.operations_authority_commit,
        "operations_authority_control_commit": authority_revision,
        "operations_authority_object_available_to_loader": True,
        "loader_authenticated_authority_body": True,
    },
    "fresh_attacks": rows,
    "fresh_invalid_total": len(rows),
    "fresh_invalid_rejected": sum(row["observed"] == "REJECT" for row in rows),
    "unsafe_accepts": sum(row["observed"] == "UNSAFE_ACCEPT" for row in rows),
    "valid_controls_total": len(controls),
    "valid_controls_accepted": sum(row["observed"] == "ACCEPT" for row in controls),
    "false_rejects": sum(row["observed"] == "FALSE_REJECT" for row in controls),
    "controls": controls,
}
canonical = json.dumps(report, sort_keys=True, separators=(",", ":")) + "\n"
(ARTIFACT_ROOT / "fresh-semantic-results.json").write_text(canonical)
print(json.dumps(report, indent=2, sort_keys=True))
