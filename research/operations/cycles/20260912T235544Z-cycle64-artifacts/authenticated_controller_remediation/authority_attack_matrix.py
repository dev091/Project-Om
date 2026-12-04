"""Replay Cycle63's 36 authority attacks against the published PR25 verifier."""

from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import base64
import json
import os
from pathlib import Path
import sys
import tempfile

from cryptography.hazmat.primitives.serialization import load_pem_private_key

HERE = Path(__file__).resolve().parent
ROOT = HERE / "published-checkout"
sys.path.insert(0, str(ROOT))

from src.brahma.evidence_adapter import load_evidence_package, local_comparison_tuple
from src.council.trusted_pr_observation import (
    ATTESTATION_SCHEMA, AUTHENTICATED_STATE, KEY_ID, TrustedPrObservationVerifier,
)
import tests.test_brahma_safe_water_contract as btc


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode() + b"\n"


def set_path(value, path, replacement):
    target = value
    for part in path[:-1]:
        target = target[part]
    target[path[-1]] = replacement


btc.ROOT = ROOT
btc.BrahmaSafeWaterContractTests.setUpClass()
try:
    receipt = load_evidence_package(
        ROOT, authority_repository_root=btc.BrahmaSafeWaterContractTests.authority_root
    )
    local_control = local_comparison_tuple(receipt)
finally:
    btc.BrahmaSafeWaterContractTests.tearDownClass()

base = json.loads((HERE / "trusted-pr-observation.json").read_bytes())
private_key = load_pem_private_key((HERE.parent / "controller-private.pem").read_bytes(), None)
now = datetime.fromisoformat(base["observed_at"][:-1] + "+00:00")

specs = [
    ("A01_caller_forged_exact_flags", None, None, "fake"),
    ("A02_wrong_pr", ("tuple", "pull_request"), 24, "normal"),
    ("A03_zero_pr", ("tuple", "pull_request"), 0, "normal"),
    ("A04_negative_pr", ("tuple", "pull_request"), -1, "normal"),
    ("A05_huge_pr", ("tuple", "pull_request"), 999999, "normal"),
    ("A06_wrong_repo_id", ("tuple", "repository_id"), 1, "normal"),
    ("A07_zero_repo_id", ("tuple", "repository_id"), 0, "normal"),
    ("A08_empty_cycle_id", ("cycle_id",), "", "normal"),
    ("A09_object_cycle_id", ("cycle_id",), {"caller": True}, "normal"),
    ("A10_changed_cycle_id", ("cycle_id",), "substitution", "normal"),
    ("A11_reset_memory_replay", None, None, "replay"),
    ("A12_persisted_record_replay", None, None, "replay"),
    ("A13_duplicate_json_key", None, None, "duplicate"),
    ("A14_local_status_promotion", None, None, "local"),
    ("A15_status_PASS", ("status",), "PASS", "normal"),
    ("A16_caller_controller", ("controller",), "caller", "normal"),
    ("A17_closed", ("tuple", "state"), "closed", "normal"),
    ("A18_not_draft", ("tuple", "draft"), False, "normal"),
    ("A19_merged", ("tuple", "merged"), True, "normal"),
    ("A20_wrong_repository", ("tuple", "repository"), "attacker/Project-Om", "normal"),
    ("A21_wrong_head", ("tuple", "head"), "1" * 40, "normal"),
    ("A22_wrong_tree", ("tuple", "tree"), "2" * 40, "normal"),
    ("A23_wrong_base", ("tuple", "base"), "3" * 40, "normal"),
    ("A24_wrong_mode", None, None, "mode"),
    ("A25_wrong_blob", None, None, "blob"),
    ("A26_stale", ("observed_at",), "2026-09-12T23:00:00Z", "normal"),
    ("A27_expired_equivalent", ("observed_at",), "2026-09-12T22:00:00Z", "normal"),
    ("A28_future", ("observed_at",), "2026-09-13T00:19:00Z", "normal"),
    ("A29_schema_drift", ("schema_version",), "project-om.trusted-pr-observation.v2", "normal"),
    ("A30_extra_field", ("caller_authenticated",), True, "normal"),
    ("A31_missing_key", None, None, "missing"),
    ("A32_bool_pr", ("tuple", "pull_request"), True, "normal"),
    ("A33_bool_repo_id", ("tuple", "repository_id"), True, "normal"),
    ("A34_string_pr", ("tuple", "pull_request"), "25", "normal"),
    ("A35_string_repo_id", ("tuple", "repository_id"), "1362058380", "normal"),
    ("A36_revoked_tuple", None, None, "revoked"),
]

rows = []
for case_id, path, replacement, mode in specs:
    candidate = deepcopy(base)
    if path:
        set_path(candidate, path, replacement)
    if mode == "mode":
        next(iter(candidate["tuple"]["trusted_paths"].values()))["mode"] = "100755"
    elif mode == "blob":
        next(iter(candidate["tuple"]["trusted_paths"].values()))["blob"] = "4" * 40
    elif mode == "missing":
        candidate.pop("evidence_boundary")
    candidate["tuple_sha256"] = sha256(canonical(candidate["tuple"])).hexdigest()
    raw = canonical(candidate)
    if mode == "duplicate":
        raw = raw.replace(b'{"controller":', b'{"controller":"caller","controller":', 1)
    attestation = {
        "content_sha256": sha256(raw).hexdigest(),
        "key_id": KEY_ID,
        "schema_version": ATTESTATION_SCHEMA,
        "signature_base64": base64.b64encode(private_key.sign(raw)).decode(),
    }
    if mode == "fake":
        attestation["signature_base64"] = base64.b64encode(b"0" * 64).decode()
    accepted = False
    error = None
    with tempfile.TemporaryDirectory(prefix="project-om-c64-matrix-") as state_text:
        state = Path(state_text)
        verifier = TrustedPrObservationVerifier(
            state_root=state, public_key=private_key.public_key().public_bytes_raw()
        )
        local = deepcopy(local_control)
        if mode == "local":
            local["authentication_state"] = AUTHENTICATED_STATE
        if mode == "replay":
            verifier.verify(raw, canonical(attestation), local=local, now=now)
            verifier = TrustedPrObservationVerifier(
                state_root=state, public_key=private_key.public_key().public_bytes_raw()
            )
        elif mode == "revoked":
            revoked = state / "revoked" / sha256(raw).hexdigest()
            revoked.parent.mkdir(parents=True)
            revoked.write_text("controller-revoked\n")
        try:
            verifier.verify(raw, canonical(attestation), local=local, now=now)
            accepted = True
        except (TypeError, ValueError) as exc:
            error = str(exc)
    rows.append({"id": case_id, "accepted": accepted, "error": error})

unsafe = [row["id"] for row in rows if row["accepted"]]
result = {
    "schema_version": "project-om.cycle64-authenticated-controller-matrix.v1",
    "target_head": local_control["revision"],
    "invalid_total": len(rows),
    "invalid_rejected": len(rows) - len(unsafe),
    "unsafe_accepts": len(unsafe),
    "unsafe_ids": unsafe,
    "rows": rows,
}
(HERE / "authority-attack-matrix.json").write_text(
    json.dumps(result, sort_keys=True, indent=2) + "\n"
)
print(json.dumps(result, sort_keys=True, indent=2))
