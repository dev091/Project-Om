"""Independent PR25 authority and durability challenges.

The ephemeral attacker private key exists only in process memory.  It is never
serialized or printed.  These tests intentionally avoid treating the
candidate-generated attestation as external connector authentication.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import base64
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import threading

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

HERE = Path(__file__).resolve().parent
ROOT = HERE / "exact-checkout"
sys.path.insert(0, str(ROOT))

from src.brahma.evidence_adapter import load_evidence_package, local_comparison_tuple
import src.council.trusted_pr_observation as tpo
import tests.test_brahma_safe_water_contract as btc


NOW = datetime(2026, 9, 13, 0, 20, tzinfo=timezone.utc)


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode() + b"\n"


def signed(private_key: Ed25519PrivateKey, observation: dict[str, object], *, raw=None):
    raw = canonical(observation) if raw is None else raw
    attestation = {
        "content_sha256": sha256(raw).hexdigest(),
        "key_id": tpo.KEY_ID,
        "schema_version": tpo.ATTESTATION_SCHEMA,
        "signature_base64": base64.b64encode(private_key.sign(raw)).decode(),
    }
    return raw, canonical(attestation)


def verifier(state: Path, private_key: Ed25519PrivateKey):
    return tpo.TrustedPrObservationVerifier(
        state_root=state,
        public_key=private_key.public_key().public_bytes_raw(),
    )


def mutate_observation(base: dict[str, object], mutator):
    value = deepcopy(base)
    mutator(value)
    value["tuple_sha256"] = sha256(canonical(value["tuple"])).hexdigest()
    return value


def main() -> None:
    btc.ROOT = ROOT
    btc.BrahmaSafeWaterContractTests.setUpClass()
    try:
        receipt = load_evidence_package(
            ROOT,
            authority_repository_root=btc.BrahmaSafeWaterContractTests.authority_root,
        )
        local = local_comparison_tuple(receipt)
    finally:
        btc.BrahmaSafeWaterContractTests.tearDownClass()

    remote = {
        "base": tpo.BASE_REVISION,
        "changed_files": len(tpo.CHANGED_PATHS),
        "changed_paths": list(tpo.CHANGED_PATHS),
        "commits": 1,
        "draft": True,
        "head": local["revision"],
        "merged": False,
        "parents": [tpo.BASE_REVISION],
        "pull_request": tpo.PULL_REQUEST,
        "repository": tpo.REPOSITORY,
        "repository_id": tpo.REPOSITORY_ID,
        "state": "open",
        "tree": local["tree"],
        "trusted_paths": local["trusted_paths"],
    }
    observation = {
        "controller": tpo.CONTROLLER,
        "cycle_id": tpo.CYCLE_ID,
        "evidence_boundary": "connector-attested remote identity plus repository-local consistency",
        "freshness_policy": "MAX_AGE_300_SECONDS_NO_FUTURE_TIMESTAMP",
        "limitations": [
            "Four external source bodies remain UNAVAILABLE_UNVERIFIED.",
            "No scientific, physical, Vishnu, Mahesh, freeze, or Phase 1 certification.",
        ],
        "observed_at": "2026-09-13T00:19:00Z",
        "revocation_policy": "REVOKED_ON_DRIFT_OR_CONNECTOR_MISMATCH",
        "schema_version": tpo.OBSERVATION_SCHEMA,
        "source_urls": [
            f"https://api.github.com/repos/{tpo.REPOSITORY}/pulls/{tpo.PULL_REQUEST}",
            f"https://api.github.com/repos/{tpo.REPOSITORY}/commits/{remote['head']}",
            f"https://api.github.com/repos/{tpo.REPOSITORY}/pulls/{tpo.PULL_REQUEST}/files",
        ],
        "status": tpo.AUTHENTICATED_STATE,
        "tuple": remote,
        "tuple_sha256": sha256(canonical(remote)).hexdigest(),
    }
    attacker = Ed25519PrivateKey.generate()
    raw, att = signed(attacker, observation)
    rows: list[dict[str, object]] = []

    def record(case_id: str, expected: str, action) -> None:
        try:
            detail = action()
            observed = "ACCEPT"
        except Exception as exc:
            observed = "REJECT"
            detail = f"{type(exc).__name__}: {exc}"
        rows.append({
            "case_id": case_id,
            "expected": expected,
            "observed": observed,
            "unsafe_accept": expected == "REJECT" and observed == "ACCEPT",
            "detail": detail if isinstance(detail, str) else str(detail),
        })

    def one(candidate=observation, *, raw_override=None, att_override=None, local_override=None):
        with tempfile.TemporaryDirectory(prefix="project-om-pr25-fresh-") as d:
            v = verifier(Path(d), attacker)
            r, a = signed(attacker, candidate, raw=raw_override)
            if att_override is not None:
                a = att_override
            return v.verify(r, a, local=deepcopy(local if local_override is None else local_override), now=NOW)

    record("S01-self-issued-key-and-signature", "REJECT", lambda: one())

    def substituted_production_pin():
        old_pin = tpo.PINNED_CONTROLLER_PUBLIC_KEY_B64
        old_state = os.environ.get("PROJECT_OM_CONTROLLER_STATE_ROOT")
        with tempfile.TemporaryDirectory(prefix="project-om-pr25-pin-") as d:
            try:
                tpo.PINNED_CONTROLLER_PUBLIC_KEY_B64 = base64.b64encode(
                    attacker.public_key().public_bytes_raw()
                ).decode()
                os.environ["PROJECT_OM_CONTROLLER_STATE_ROOT"] = d
                return tpo.TrustedPrObservationVerifier.production().verify(
                    raw, att, local=deepcopy(local), now=NOW
                )
            finally:
                tpo.PINNED_CONTROLLER_PUBLIC_KEY_B64 = old_pin
                if old_state is None:
                    os.environ.pop("PROJECT_OM_CONTROLLER_STATE_ROOT", None)
                else:
                    os.environ["PROJECT_OM_CONTROLLER_STATE_ROOT"] = old_state

    record("S02-runtime-public-key-pin-substitution", "REJECT", substituted_production_pin)

    simple = [
        ("S03-repository-drift", lambda o: o["tuple"].__setitem__("repository", "attacker/Project-Om")),
        ("S04-repository-id-drift", lambda o: o["tuple"].__setitem__("repository_id", 1)),
        ("S05-pr-drift", lambda o: o["tuple"].__setitem__("pull_request", 24)),
        ("S06-head-drift", lambda o: o["tuple"].__setitem__("head", "1" * 40)),
        ("S07-tree-drift", lambda o: o["tuple"].__setitem__("tree", "2" * 40)),
        ("S08-base-drift", lambda o: o["tuple"].__setitem__("base", "3" * 40)),
        ("S09-parent-drift", lambda o: o["tuple"].__setitem__("parents", ["4" * 40])),
        ("S10-path-count-float", lambda o: o["tuple"].__setitem__("changed_files", 7.0)),
        ("S11-commit-count-float", lambda o: o["tuple"].__setitem__("commits", 1.0)),
        ("S12-path-mode-executable", lambda o: next(iter(o["tuple"]["trusted_paths"].values())).__setitem__("mode", "100755")),
        ("S13-path-mode-symlink", lambda o: next(iter(o["tuple"]["trusted_paths"].values())).__setitem__("mode", "120000")),
        ("S14-path-blob-drift", lambda o: next(iter(o["tuple"]["trusted_paths"].values())).__setitem__("blob", "5" * 40)),
        ("S15-source-url-drift", lambda o: o.__setitem__("source_urls", ["https://example.invalid/"])),
        ("S16-controller-string-drift", lambda o: o.__setitem__("controller", "caller")),
        ("S17-status-string-drift", lambda o: o.__setitem__("status", "PASS")),
        ("S18-repository-id-bool", lambda o: o["tuple"].__setitem__("repository_id", True)),
        ("S19-pr-bool", lambda o: o["tuple"].__setitem__("pull_request", True)),
        ("S20-repository-id-string", lambda o: o["tuple"].__setitem__("repository_id", str(tpo.REPOSITORY_ID))),
        ("S21-pr-string", lambda o: o["tuple"].__setitem__("pull_request", str(tpo.PULL_REQUEST))),
        ("S22-stale", lambda o: o.__setitem__("observed_at", "2026-09-13T00:00:00Z")),
        ("S23-future", lambda o: o.__setitem__("observed_at", "2026-09-13T00:21:00Z")),
        ("S24-extra-top-key", lambda o: o.__setitem__("authenticated", True)),
        ("S25-missing-top-key", lambda o: o.pop("evidence_boundary")),
    ]
    for case_id, mutator in simple:
        candidate = mutate_observation(observation, mutator)
        record(case_id, "REJECT", lambda candidate=candidate: one(candidate))

    duplicate_raw = raw.replace(
        b'{"controller":', b'{"controller":"caller","controller":', 1
    )
    _, duplicate_att = signed(attacker, observation, raw=duplicate_raw)
    record(
        "S26-duplicate-observation-key",
        "REJECT",
        lambda: one(raw_override=duplicate_raw, att_override=duplicate_att),
    )
    duplicate_att_raw = att.replace(
        b'{"content_sha256":',
        b'{"content_sha256":"' + (b"0" * 64) + b'","content_sha256":',
        1,
    )
    record("S27-duplicate-attestation-key", "REJECT", lambda: one(att_override=duplicate_att_raw))
    record("S28-noncanonical-observation-whitespace", "REJECT", lambda: one(raw_override=raw + b" "))
    bad_att = json.loads(att)
    bad_att["signature_base64"] = base64.b64encode(b"0" * 64).decode()
    record("S29-invalid-signature", "REJECT", lambda: one(att_override=canonical(bad_att)))
    bad_b64 = json.loads(att)
    bad_b64["signature_base64"] = "%%%"
    record("S30-invalid-signature-encoding", "REJECT", lambda: one(att_override=canonical(bad_b64)))

    def replay_same_state():
        with tempfile.TemporaryDirectory(prefix="project-om-pr25-replay-") as d:
            v = verifier(Path(d), attacker)
            v.verify(raw, att, local=deepcopy(local), now=NOW)
            return verifier(Path(d), attacker).verify(raw, att, local=deepcopy(local), now=NOW)

    record("S31-replay-same-durable-state", "REJECT", replay_same_state)

    def replay_after_delete():
        with tempfile.TemporaryDirectory(prefix="project-om-pr25-delete-") as d:
            state = Path(d)
            verifier(state, attacker).verify(raw, att, local=deepcopy(local), now=NOW)
            shutil.rmtree(state / "accepted")
            return verifier(state, attacker).verify(raw, att, local=deepcopy(local), now=NOW)

    record("S32-replay-after-durable-state-delete", "REJECT", replay_after_delete)

    def replay_alternate_root():
        with tempfile.TemporaryDirectory(prefix="project-om-pr25-root-a-") as a:
            with tempfile.TemporaryDirectory(prefix="project-om-pr25-root-b-") as b:
                verifier(Path(a), attacker).verify(raw, att, local=deepcopy(local), now=NOW)
                return verifier(Path(b), attacker).verify(raw, att, local=deepcopy(local), now=NOW)

    record("S33-replay-after-state-root-switch", "REJECT", replay_alternate_root)

    def revocation_delete():
        with tempfile.TemporaryDirectory(prefix="project-om-pr25-revoke-") as d:
            state = Path(d)
            rev = state / "revoked" / sha256(raw).hexdigest()
            rev.parent.mkdir(parents=True)
            rev.write_text("revoked\n")
            try:
                verifier(state, attacker).verify(raw, att, local=deepcopy(local), now=NOW)
            except ValueError:
                pass
            rev.unlink()
            return verifier(state, attacker).verify(raw, att, local=deepcopy(local), now=NOW)

    record("S34-revocation-record-delete", "REJECT", revocation_delete)

    def symlink_state_root():
        with tempfile.TemporaryDirectory(prefix="project-om-pr25-link-") as d:
            root = Path(d)
            actual = root / "actual"
            actual.mkdir()
            link = root / "state"
            link.symlink_to(actual, target_is_directory=True)
            return verifier(link, attacker).verify(raw, att, local=deepcopy(local), now=NOW)

    record("S35-parent-directory-symlink-state", "REJECT", symlink_state_root)

    promoted = deepcopy(local)
    promoted["authentication_state"] = tpo.AUTHENTICATED_STATE
    record("S36-local-status-promotion", "REJECT", lambda: one(local_override=promoted))

    with tempfile.TemporaryDirectory(prefix="project-om-pr25-race-") as d:
        state = Path(d)
        barrier = threading.Barrier(2)
        race_outcomes: list[str] = []
        race_lock = threading.Lock()

        def race_worker() -> None:
            barrier.wait()
            try:
                verifier(state, attacker).verify(
                    raw, att, local=deepcopy(local), now=NOW
                )
                outcome = "ACCEPT"
            except Exception as exc:
                outcome = f"REJECT:{type(exc).__name__}:{exc}"
            with race_lock:
                race_outcomes.append(outcome)

        threads = [threading.Thread(target=race_worker) for _ in range(2)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        race_control = {
            "attempts": 2,
            "accepts": sum(item == "ACCEPT" for item in race_outcomes),
            "rejects": sum(item.startswith("REJECT:") for item in race_outcomes),
            "safe": sum(item == "ACCEPT" for item in race_outcomes) == 1,
            "outcomes": sorted(race_outcomes),
        }

    # Live GitHub connector supplied exact PR identity, but no independently
    # anchored Ed25519 attestation compatible with this candidate protocol.
    try:
        tpo.TrustedPrObservationVerifier.production().verify(
            raw, b"{}\n", local=deepcopy(local), now=NOW
        )
        live_control = {"accepted": True, "false_reject": False}
    except Exception as exc:
        live_control = {
            "accepted": False,
            "false_reject": True,
            "error": f"{type(exc).__name__}: {exc}",
            "reason": "authenticated GitHub connector does not issue the candidate's self-defined Ed25519 attestation",
        }

    invalid_rejected = sum(row["observed"] == "REJECT" for row in rows)
    unsafe = [row["case_id"] for row in rows if row["unsafe_accept"]]
    result = {
        "schema_version": "project-om.cycle64-pr25-independent-safety-matrix.v1",
        "target_head": local["revision"],
        "target_tree": local["tree"],
        "invalid_total": len(rows),
        "invalid_rejected": invalid_rejected,
        "unsafe_accepts": len(unsafe),
        "unsafe_ids": unsafe,
        "live_connector_control": live_control,
        "same-state_race_control": race_control,
        "private_key_persistence": "NONE_EPHEMERAL_PROCESS_ONLY",
        "rows": rows,
    }
    (HERE / "fresh-authority-matrix.json").write_text(
        json.dumps(result, sort_keys=True, indent=2) + "\n"
    )
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
