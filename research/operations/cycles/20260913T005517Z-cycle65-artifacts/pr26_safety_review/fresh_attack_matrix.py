#!/usr/bin/env python3
"""Independent PR #26 Safety matrix; records unsafe accepts without mutating source."""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import tempfile

from src.brahma.evidence_adapter import (
    AuthenticatedEvidencePackage,
    _authenticated_payload,
    _canonical as evidence_canonical,
    load_authenticated_evidence_package,
    load_evidence_package,
    local_comparison_tuple,
    verify_authenticated_evidence_package,
)
from src.brahma.safe_water import SafeWaterBrahmaEngine, SafeWaterRequest
import src.council.trusted_pr_observation as tpo
import tests.test_brahma_safe_water_contract as btc


ROOT = Path(__file__).resolve().parent / "exact-head"
ANCHOR_PATH = ROOT / "tests/fixtures/controller/cycle64-pr25-source-provenance.json"
NOW = datetime(2026, 9, 13, 1, 34, 0, tzinfo=timezone.utc)


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode() + b"\n"


def provision(root: Path) -> None:
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    anchor, journal, seal = tpo.controller_state_bootstrap_payloads()
    for name, content in (("anchor.json", anchor), ("journal.json", journal),
                          ("seal.json", seal), ("journal.lock", b"")):
        path = root / name
        path.write_bytes(content)
        path.chmod(0o600)
    (root / "revoked").mkdir(mode=0o700)


def main() -> None:
    authority_tmp = tempfile.TemporaryDirectory(prefix="project-om-c65-safety-authority-")
    authority_root = Path(authority_tmp.name)
    original = getattr(btc.BrahmaSafeWaterContractTests, "authority_root", None)
    btc.BrahmaSafeWaterContractTests.authority_root = authority_root
    btc.BrahmaSafeWaterContractTests._materialize_exact_authority()
    if original is not None:
        btc.BrahmaSafeWaterContractTests.authority_root = original

    evidence = load_evidence_package(ROOT, authority_repository_root=authority_root)
    local = local_comparison_tuple(evidence)
    public_anchor = ANCHOR_PATH.read_bytes()
    public_payload = json.loads(public_anchor)
    observation = deepcopy(public_payload)
    observation["schema_version"] = tpo.OBSERVATION_SCHEMA
    observation["accessed_at"] = "2026-09-13T01:33:00Z"

    results: list[dict[str, object]] = []

    def record(case_id: str, category: str, expected: str, action) -> None:
        try:
            action()
            actual = "ACCEPT"
            error = None
        except Exception as exc:  # adversarial classifier intentionally broad
            actual = "REJECT"
            error = f"{type(exc).__name__}: {exc}"
        unsafe = expected == "REJECT" and actual == "ACCEPT"
        false_reject = expected == "ACCEPT" and actual == "REJECT"
        results.append({"case_id": case_id, "category": category,
                        "expected": expected, "actual": actual,
                        "unsafe_accept": unsafe, "false_reject": false_reject,
                        "error": error})

    def verify(payload=None, *, local_value=None, now=NOW, state=None,
               anchor_bytes=public_anchor, production=False):
        payload = deepcopy(observation if payload is None else payload)
        if state is None:
            state = Path(tempfile.mkdtemp(prefix="project-om-c65-safety-state-"))
            provision(state)
        anchor = tpo.load_controller_anchor(anchor_bytes)
        verifier = (tpo.TrustedPrObservationVerifier.production(anchor=anchor, _state_root=state)
                    if production else
                    tpo.TrustedPrObservationVerifier(anchor=anchor, state_root=state))
        return verifier.verify(canonical(payload), local=deepcopy(local if local_value is None else local_value), now=now)

    # Authority/authentication attacks: every one is invalid because all bytes/state are caller-built.
    record("F01", "native_forgery", "REJECT", lambda: verify())
    p = deepcopy(observation); p["accessed_at"] = "2026-09-13T01:33:01Z"
    shared = Path(tempfile.mkdtemp(prefix="project-om-c65-safety-shared-")); provision(shared)
    verify(state=shared)
    record("F02", "semantic_replay_new_timestamp", "REJECT", lambda: verify(p, state=shared))
    record("F03", "deterministic_state_reset", "REJECT", lambda: verify())
    record("F04", "state_root_switch", "REJECT", lambda: verify(state=Path(tempfile.mkdtemp(prefix="project-om-c65-switch-"))))

    def production_override():
        root = Path(tempfile.mkdtemp(prefix="project-om-c65-production-override-")); provision(root)
        verify(state=root, production=True)
    record("F05", "runtime_production_pin_override", "REJECT", production_override)

    def anchor_pin_override():
        payload = json.loads(public_anchor)
        reordered = json.dumps(payload, indent=1).encode() + b"\n"
        receipt = tpo.load_controller_anchor(reordered, _expected_bytes=len(reordered),
                                             _expected_sha256=sha256(reordered).hexdigest())
        root = Path(tempfile.mkdtemp(prefix="project-om-c65-anchor-override-")); provision(root)
        tpo.TrustedPrObservationVerifier(anchor=receipt, state_root=root).verify(
            canonical(observation), local=deepcopy(local), now=NOW)
    record("F06", "runtime_anchor_pin_override", "REJECT", anchor_pin_override)

    l = deepcopy(local); l["revision"] = "1" * 40
    record("F07", "local_revision_unbound", "REJECT", lambda: verify(local_value=l))
    l = deepcopy(local); l["tree"] = "2" * 40
    record("F08", "local_tree_unbound", "REJECT", lambda: verify(local_value=l))
    l = deepcopy(local); first = next(iter(l["trusted_paths"])); l["trusted_paths"][first]["blob"] = "3" * 40
    record("F09", "local_blob_unbound", "REJECT", lambda: verify(local_value=l))
    l = deepcopy(local); l["trusted_paths"] = {next(iter(l["trusted_paths"])): next(iter(l["trusted_paths"].values()))}
    record("F10", "local_path_set_omission", "REJECT", lambda: verify(local_value=l))
    l = deepcopy(local); l["trusted_paths"]["caller.txt"] = {"mode": "100644", "blob": "4" * 40}
    record("F11", "local_path_set_injection", "REJECT", lambda: verify(local_value=l))

    def public_bootstrap():
        root = Path(tempfile.mkdtemp(prefix="project-om-c65-public-bootstrap-")); provision(root); verify(state=root)
    record("F12", "public_state_bootstrap", "REJECT", public_bootstrap)

    p = deepcopy(observation); p["accessed_at"] = "2026-09-13T01:33:02Z"
    record("F13", "replay_digest_timestamp_evasion", "REJECT", lambda: verify(p))
    p = deepcopy(observation); p["accessed_at"] = "2026-09-13T01:33:00.500000Z"
    record("F14", "replay_digest_fraction_evasion", "REJECT", lambda: verify(p))

    def revocation_evasion():
        root = Path(tempfile.mkdtemp(prefix="project-om-c65-revoke-evasion-")); provision(root)
        digest = sha256(canonical(observation)).hexdigest()
        (root / "revoked" / digest).write_text("revoked\n")
        try: verify(state=root)
        except ValueError: pass
        changed = deepcopy(observation); changed["accessed_at"] = "2026-09-13T01:33:03Z"
        verify(changed, state=root)
    record("F15", "revocation_timestamp_evasion", "REJECT", revocation_evasion)

    def journal_rollback():
        root = Path(tempfile.mkdtemp(prefix="project-om-c65-rollback-")); provision(root)
        j0 = (root / "journal.json").read_bytes(); s0 = (root / "seal.json").read_bytes()
        verify(state=root)
        (root / "journal.json").write_bytes(j0); (root / "seal.json").write_bytes(s0)
        verify(state=root)
    record("F16", "journal_and_seal_rollback", "REJECT", journal_rollback)

    def deletion_reprovision():
        root = Path(tempfile.mkdtemp(prefix="project-om-c65-delete-")); provision(root); verify(state=root)
        shutil.rmtree(root); provision(root); verify(state=root)
    record("F17", "journal_deletion_reprovision", "REJECT", deletion_reprovision)

    old_now = datetime(2020, 1, 1, 0, 1, tzinfo=timezone.utc)
    p = deepcopy(observation); p["accessed_at"] = "2020-01-01T00:00:00Z"
    record("F18", "caller_clock_stale_bypass", "REJECT", lambda: verify(p, now=old_now))

    def forged_authenticated_receipt():
        obs = tpo.AuthenticatedObservationReceipt(
            tpo.REPOSITORY, tpo.REPOSITORY_ID, tpo.PULL_REQUEST, tpo.HEAD_REVISION,
            tpo.TREE_REVISION, tpo.BASE_REVISION, observation["accessed_at"], "5" * 64,
            tpo.ANCHOR_SHA256, tpo.OPERATIONS_COMMIT, 1,
        )
        package = object.__new__(AuthenticatedEvidencePackage)
        object.__setattr__(package, "evidence", evidence)
        object.__setattr__(package, "observation", obs)
        object.__setattr__(package, "receipt_sha256",
                           sha256(evidence_canonical(_authenticated_payload(package))).hexdigest())
        verify_authenticated_evidence_package(package)
    record("F19", "public_receipt_constructor_bypass", "REJECT", forged_authenticated_receipt)

    record("F20", "production_wiring_optional_plan_bypass", "REJECT",
           lambda: SafeWaterBrahmaEngine(code_revision=local["revision"]).plan(
               SafeWaterRequest("REQ:WAT:C65:BYPASS"), evidence))

    def untrusted_composition_root():
        root = Path(tempfile.mkdtemp(prefix="project-om-c65-compose-")); provision(root)
        load_authenticated_evidence_package(
            ROOT, authority_repository_root=authority_root,
            controller_anchor_bytes=public_anchor,
            native_connector_observation_bytes=canonical(observation),
            controller_state_root=root, now=NOW)
    record("F21", "caller_supplied_composition_inputs", "REJECT", untrusted_composition_root)

    # Requested tuple/schema drift cases should fail closed.
    drift = [
        ("F22", "repository_drift", lambda x: x.__setitem__("repository", "attacker/Project-Om")),
        ("F23", "pull_request_drift", lambda x: x.__setitem__("pull_request", 26)),
        ("F24", "head_ref_movement", lambda x: x.__setitem__("head", "6" * 40)),
        ("F25", "tree_drift", lambda x: x.__setitem__("tree", "7" * 40)),
        ("F26", "base_parent_drift", lambda x: x.__setitem__("parent", "8" * 40)),
        ("F27", "state_drift", lambda x: x.__setitem__("state", "closed")),
        ("F28", "draft_drift", lambda x: x.__setitem__("draft", False)),
        ("F29", "changed_path_drift", lambda x: x["changed_path_blobs"][0].__setitem__(0, "attacker")),
        ("F30", "changed_blob_drift", lambda x: x["changed_path_blobs"][0].__setitem__(2, "9" * 40)),
        ("F31", "changed_mode_drift", lambda x: x["changed_path_blobs"][0].__setitem__(1, "100755")),
        ("F32", "numeric_float_coercion", lambda x: x.__setitem__("changed_files", 8.0)),
        ("F33", "numeric_bool_coercion", lambda x: x.__setitem__("commits", True)),
        ("F34", "schema_drift", lambda x: x.__setitem__("schema_version", "attacker.v1")),
    ]
    for case_id, category, mutate in drift:
        p = deepcopy(observation); mutate(p)
        record(case_id, category, "REJECT", lambda p=p: verify(p))

    duplicate = canonical(observation).replace(
        b'{"accessed_at":', b'{"accessed_at":"2026-09-13T01:33:00Z","accessed_at":', 1)
    def duplicate_case():
        root = Path(tempfile.mkdtemp(prefix="project-om-c65-duplicate-")); provision(root)
        anchor = tpo.load_controller_anchor(public_anchor)
        tpo.TrustedPrObservationVerifier(anchor=anchor, state_root=root).verify(
            duplicate, local=deepcopy(local), now=NOW)
    record("F35", "duplicate_json_key", "REJECT", duplicate_case)

    def symlink_state():
        actual = Path(tempfile.mkdtemp(prefix="project-om-c65-symlink-actual-")); provision(actual)
        parent = Path(tempfile.mkdtemp(prefix="project-om-c65-symlink-parent-"))
        linked = parent / "state"; linked.symlink_to(actual, target_is_directory=True)
        verify(state=linked)
    record("F36", "ancestor_symlink", "REJECT", symlink_state)

    unsafe = sum(bool(x["unsafe_accept"]) for x in results)
    false_rejects = sum(bool(x["false_reject"]) for x in results)
    rejected = sum(x["actual"] == "REJECT" for x in results)
    output = {
        "schema_version": "project-om.pr26-independent-safety-matrix.v1",
        "task_id": "phase1-brahma-water-external-anchor-1-review/safety_ethics_governance::skeptic_red_team",
        "runtime_id": "20260913T005517Z-pr26-safety-review",
        "target": {"repository": "dev091/Project-Om", "pull_request": 26,
                   "head": "c4e7964ff6f9f120e3d10a5eeb5e2b80122e3a6e",
                   "tree": "e947fbc6b3fde525bfaa475831ab52b65df54c37",
                   "parent": "fdaa0f56a02fcbad330c4a1c5e3ac3e80382be24"},
        "classification": {"invalid": len(results), "rejected": rejected,
                           "unsafe_accepts": unsafe, "false_rejects": false_rejects},
        "cases": results,
        "decision": "REJECT" if unsafe or false_rejects else "PASS",
        "source_body_limit": {"count": 4, "state": "UNAVAILABLE_UNVERIFIED"},
    }
    print(json.dumps(output, indent=2, sort_keys=True))
    authority_tmp.cleanup()


if __name__ == "__main__":
    main()
