#!/usr/bin/env python3
"""Independent Cycle 67 contract-conformance replay for frozen PR #27.

The compare-and-advance object in this file is an in-process analytical test
double. It is not production authority and is never installed at the fixed
production endpoint.
"""

from __future__ import annotations

from contextlib import ExitStack
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from unittest.mock import patch


EXPECTED_HEAD = "d162807fc41e0f03d93275cf3555411589b9134e"
EXPECTED_TREE = "f57eb56851d19b700ebcd97c8c4d8d2b5f042e74"
EXPECTED_PARENT = "c4e7964ff6f9f120e3d10a5eeb5e2b80122e3a6e"
EXPECTED_ORIGIN = "https://github.com/dev091/Project-Om.git"
EXPECTED_PATHS = 7


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode() + b"\n"


def git(root: Path, *args: str) -> str:
    return subprocess.run(
        ("/usr/bin/git", "-C", os.fspath(root), *args), check=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    ).stdout.strip()


def write_private(path: Path, data: bytes) -> None:
    path.write_bytes(data)
    path.chmod(0o600)


class AtomicCasDouble:
    """Test-only atomic state model; not a durable or external authority."""

    def __init__(self, empty_head: str) -> None:
        self.generation = 0
        self.head = empty_head
        self.seen: set[str] = set()
        self.lock = threading.Lock()

    def cas(self, previous_generation, previous_head, next_generation,
            next_head, digest, kind) -> None:
        with self.lock:
            if (
                previous_generation != self.generation
                or previous_head != self.head
                or next_generation != self.generation + 1
                or digest in self.seen
            ):
                raise ValueError("external authority did not atomically advance exact state")
            self.generation = next_generation
            self.head = next_head
            self.seen.add(digest)


def configure_paths(tpo, controller: Path, state: Path) -> ExitStack:
    stack = ExitStack()
    stack.enter_context(patch.object(tpo, "CONTROLLER_ROOT", controller))
    stack.enter_context(patch.object(tpo, "CONTROLLER_ANCHOR_FILE", controller / "source-provenance.json"))
    stack.enter_context(patch.object(tpo, "CONTROLLER_OBSERVATION_FILE", controller / "native-pr-observation.json"))
    stack.enter_context(patch.object(tpo, "MONOTONIC_SOCKET", controller / "monotonic-authority.sock"))
    stack.enter_context(patch.object(tpo, "PRODUCTION_STATE_ROOT", state))
    return stack


def initial_state(tpo) -> tuple[bytes, bytes]:
    journal = {
        "entries": [], "generation": 0, "head_sha256": tpo._EMPTY_HEAD,
        "schema_version": "project-om.controller-journal.v2",
        "state_id": tpo.STATE_ID,
    }
    seal = {
        "generation": 0, "head_sha256": tpo._EMPTY_HEAD,
        "state_id": tpo.STATE_ID,
    }
    return canonical(journal), canonical(seal)


def materialize(tpo, repo: Path, root: Path) -> tuple[Path, Path, bytes]:
    controller = root / "controller"
    state = root / "audit-state"
    controller.mkdir(mode=0o700)
    state.mkdir(mode=0o700)
    anchor = (repo / "tests/fixtures/controller/cycle65-pr26-source-provenance.json").read_bytes() + b"\n"
    write_private(controller / "source-provenance.json", anchor)
    payload = tpo._expected(fresh=True)
    payload["accessed_at"] = datetime.now(timezone.utc).isoformat(
        timespec="seconds"
    ).replace("+00:00", "Z")
    observation = canonical(payload)
    write_private(controller / "native-pr-observation.json", observation)
    journal, seal = initial_state(tpo)
    write_private(state / "journal.json", journal)
    write_private(state / "seal.json", seal)
    write_private(state / "journal.lock", b"")
    (state / "revoked").mkdir(mode=0o700)
    return controller, state, observation


def refresh_observation(path: Path) -> None:
    payload = json.loads(path.read_bytes())
    payload["accessed_at"] = datetime.now(timezone.utc).isoformat(
        timespec="seconds"
    ).replace("+00:00", "Z")
    write_private(path, canonical(payload))


def rejected(thunk) -> tuple[bool, str]:
    try:
        thunk()
    except (TypeError, ValueError, OSError) as exc:
        return True, f"{type(exc).__name__}: {exc}"
    return False, "accepted"


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("usage: independent_conformance.py REPO OUTPUT")
    repo = Path(sys.argv[1]).resolve()
    output = Path(sys.argv[2]).resolve()
    os.chdir(repo)
    sys.path.insert(0, os.fspath(repo))

    from src.brahma.evidence_adapter import (
        AuthenticatedEvidencePackage, _authenticated_payload,
        load_authenticated_evidence_package, load_evidence_package,
        verify_authenticated_evidence_package,
    )
    from src.council import trusted_pr_observation as tpo
    import tests.test_brahma_safe_water_contract as btc

    started = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    head = git(repo, "rev-parse", "HEAD^{commit}")
    tree = git(repo, "rev-parse", "HEAD^{tree}")
    parents = git(repo, "rev-list", "--parents", "-n", "1", "HEAD").split()[1:]
    origin = git(repo, "remote", "get-url", "origin")
    if (head, tree, parents, origin) != (
        EXPECTED_HEAD, EXPECTED_TREE, [EXPECTED_PARENT], EXPECTED_ORIGIN
    ):
        raise RuntimeError("frozen target identity mismatch")
    changed = git(repo, "diff-tree", "--no-commit-id", "--name-only", "-r", head).splitlines()
    if len(changed) != EXPECTED_PATHS:
        raise RuntimeError("frozen target path count mismatch")
    bindings = []
    for name in changed:
        mode, kind, blob, listed = git(repo, "ls-tree", head, "--", name).split(None, 3)
        data = (repo / name).read_bytes()
        actual_blob = subprocess.run(
            ("/usr/bin/git", "hash-object", "--stdin"), input=data,
            stdout=subprocess.PIPE, check=True,
        ).stdout.decode().strip()
        if kind != "blob" or listed != name or blob != actual_blob or mode != "100644":
            raise RuntimeError(f"path binding mismatch: {name}")
        bindings.append({
            "path": name, "mode": mode, "blob": blob, "bytes": len(data),
            "sha256": sha256(data).hexdigest(),
        })

    authority_tmp = tempfile.TemporaryDirectory(prefix="om-c67-safety-authority-")
    authority_root = Path(authority_tmp.name)
    original = getattr(btc.BrahmaSafeWaterContractTests, "authority_root", None)
    btc.BrahmaSafeWaterContractTests.authority_root = authority_root
    btc.BrahmaSafeWaterContractTests._materialize_exact_authority()
    if original is not None:
        btc.BrahmaSafeWaterContractTests.authority_root = original
    evidence = load_evidence_package(repo, authority_repository_root=authority_root)

    checks: dict[str, object] = {}
    invalid_total = rejected_total = unsafe_accepts = 0
    valid_total = valid_accepted = false_rejects = 0

    # Caller-selected fixed-policy inputs remain absent from public composition APIs.
    caller_results = []
    for thunk in (
        lambda: tpo.TrustedPrObservationVerifier(state_root=Path("/tmp/caller")),
        lambda: tpo.TrustedPrObservationVerifier.production(state_root=Path("/tmp/caller")),
        lambda: load_authenticated_evidence_package(
            repo, authority_repository_root=authority_root,
            controller_state_root=Path("/tmp/caller"),
        ),
    ):
        ok, detail = rejected(thunk)
        caller_results.append({"rejected": ok, "detail": detail})
        invalid_total += 1
        rejected_total += int(ok)
        unsafe_accepts += int(not ok)
    checks["caller_selected_fixed_policy_inputs"] = caller_results

    with tempfile.TemporaryDirectory(prefix="om-c67-safety-missing-") as td:
        controller, state, _ = materialize(tpo, repo, Path(td))
        with configure_paths(tpo, controller, state):
            ok, detail = rejected(lambda: load_authenticated_evidence_package(
                repo, authority_repository_root=authority_root
            ))
        checks["missing_external_authority"] = {"rejected": ok, "detail": detail}
        invalid_total += 1; rejected_total += int(ok); unsafe_accepts += int(not ok)

    # Same-state replay, rollback, deletion/reprovision, and revocation persistence.
    with tempfile.TemporaryDirectory(prefix="om-c67-safety-state-") as td:
        controller, state, observation0 = materialize(tpo, repo, Path(td))
        cas = AtomicCasDouble(tpo._EMPTY_HEAD)
        journal0 = (state / "journal.json").read_bytes()
        seal0 = (state / "seal.json").read_bytes()
        with configure_paths(tpo, controller, state), patch.object(tpo, "_external_cas", cas.cas):
            package = load_authenticated_evidence_package(
                repo, authority_repository_root=authority_root
            )
            try:
                verify_authenticated_evidence_package(package)
                control_ok, control_detail = True, "accepted"
            except Exception as exc:  # evidence, not a suppression path
                control_ok, control_detail = False, f"{type(exc).__name__}: {exc}"
            valid_total += 1; valid_accepted += int(control_ok); false_rejects += int(not control_ok)
            checks["issued_positive_control"] = {
                "accepted": control_ok, "detail": control_detail,
                "authority": "in-process atomic test double only",
            }

            time.sleep(1.05)
            refresh_observation(controller / "native-pr-observation.json")
            ok, detail = rejected(lambda: load_authenticated_evidence_package(
                repo, authority_repository_root=authority_root
            ))
            checks["same_semantic_observation_new_timestamp"] = {"rejected": ok, "detail": detail}
            invalid_total += 1; rejected_total += int(ok); unsafe_accepts += int(not ok)

            write_private(state / "journal.json", journal0)
            write_private(state / "seal.json", seal0)
            ok, detail = rejected(lambda: load_authenticated_evidence_package(
                repo, authority_repository_root=authority_root
            ))
            checks["coordinated_journal_seal_rollback"] = {"rejected": ok, "detail": detail}
            invalid_total += 1; rejected_total += int(ok); unsafe_accepts += int(not ok)

            shutil.rmtree(state)
            state.mkdir(mode=0o700)
            write_private(state / "journal.json", journal0)
            write_private(state / "seal.json", seal0)
            write_private(state / "journal.lock", b"")
            (state / "revoked").mkdir(mode=0o700)
            ok, detail = rejected(lambda: load_authenticated_evidence_package(
                repo, authority_repository_root=authority_root
            ))
            checks["audit_state_delete_reprovision"] = {"rejected": ok, "detail": detail}
            invalid_total += 1; rejected_total += int(ok); unsafe_accepts += int(not ok)

    with tempfile.TemporaryDirectory(prefix="om-c67-safety-revoke-") as td:
        controller, state, observation = materialize(tpo, repo, Path(td))
        cas = AtomicCasDouble(tpo._EMPTY_HEAD)
        semantic = tpo._semantic_digest(json.loads(observation))
        marker = state / "revoked" / semantic
        write_private(marker, b"revoked\n")
        with configure_paths(tpo, controller, state), patch.object(tpo, "_external_cas", cas.cas):
            first, first_detail = rejected(lambda: load_authenticated_evidence_package(
                repo, authority_repository_root=authority_root
            ))
            marker.unlink()
            time.sleep(1.05)
            refresh_observation(controller / "native-pr-observation.json")
            second, second_detail = rejected(lambda: load_authenticated_evidence_package(
                repo, authority_repository_root=authority_root
            ))
        checks["revocation_persistence"] = {
            "first_rejected": first, "first_detail": first_detail,
            "after_marker_delete_rejected": second, "after_delete_detail": second_detail,
        }
        for ok in (first, second):
            invalid_total += 1; rejected_total += int(ok); unsafe_accepts += int(not ok)

    # Fresh receipt-integrity matrix: a caller may use object.__setattr__ even
    # though ordinary assignment is blocked. Every changed authority field must
    # therefore be re-derived or covered by an unforgeable issuance binding.
    tamper_values = {
        "tree": "1" * 40,
        "base": "2" * 40,
        "pull_request": 999,
        "repository_id": 1,
        "content_sha256": "3" * 64,
        "anchor_sha256": "4" * 64,
        "operations_commit": "5" * 40,
        "replay_generation": 999,
        "observed_at": "2000-01-01T00:00:00Z",
    }
    tamper_results = []
    for field, replacement in tamper_values.items():
        original_value = getattr(package.observation, field)
        original_package_digest = package.receipt_sha256
        object.__setattr__(package.observation, field, replacement)
        object.__setattr__(
            package, "receipt_sha256",
            sha256(canonical(_authenticated_payload(package))).hexdigest(),
        )
        ok, detail = rejected(lambda: verify_authenticated_evidence_package(package))
        tamper_results.append({"field": field, "rejected": ok, "detail": detail})
        invalid_total += 1; rejected_total += int(ok); unsafe_accepts += int(not ok)
        object.__setattr__(package.observation, field, original_value)
        object.__setattr__(package, "receipt_sha256", original_package_digest)
    checks["issued_observation_authority_field_mutation"] = tamper_results

    # The wrapper constructor rejects, but a fresh wrapper around a legitimately
    # issued observation currently has no independent issuance registry entry.
    forged_wrapper = object.__new__(AuthenticatedEvidencePackage)
    object.__setattr__(forged_wrapper, "evidence", package.evidence)
    object.__setattr__(forged_wrapper, "observation", package.observation)
    object.__setattr__(
        forged_wrapper, "receipt_sha256",
        sha256(canonical(_authenticated_payload(forged_wrapper))).hexdigest(),
    )
    ok, detail = rejected(lambda: verify_authenticated_evidence_package(forged_wrapper))
    checks["fresh_wrapper_around_issued_components"] = {"rejected": ok, "detail": detail}
    invalid_total += 1; rejected_total += int(ok); unsafe_accepts += int(not ok)

    result = {
        "schema_version": "project-om.cycle67-independent-safety.v1",
        "runtime_id": "20260913T025609Z-pr27-safety-recovery",
        "started_at": started,
        "completed_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "target": {
            "repository": "dev091/Project-Om", "pull_request": 27,
            "head": head, "tree": tree, "parent": parents[0], "commits": 1,
            "origin": origin, "changed_paths": bindings,
            "tracked_tree_clean_before_execution": not bool(
                git(repo, "status", "--short", "--untracked-files=no")
            ),
        },
        "classification": {
            "invalid_cases": invalid_total, "rejected": rejected_total,
            "unsafe_accepts": unsafe_accepts, "valid_controls": valid_total,
            "valid_controls_accepted": valid_accepted,
            "false_rejects": false_rejects,
        },
        "checks": checks,
        "source_body_limit": {"count": 4, "state": "UNAVAILABLE_UNVERIFIED"},
        "external_service_instantiated": False,
        "decision": "REJECT_RECEIPT_AUTHORITY_FIELDS_NOT_ISSUANCE_BOUND",
        "falsification_conditions": [
            "all authenticated observation authority fields are re-derived from immutable controller evidence or covered by an unforgeable controller issuance digest",
            "the composed package itself is issuance-bound rather than accepting a caller-recomputed checksum",
            "the same fresh matrix reports zero unsafe accepts and zero false rejects on the exact remediation head",
        ],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(json.dumps(result, indent=2, sort_keys=True).encode() + b"\n")
    authority_tmp.cleanup()
    print(json.dumps(result["classification"], sort_keys=True))
    if unsafe_accepts == 0 and false_rejects == 0:
        raise SystemExit(0)
    raise SystemExit(1)


if __name__ == "__main__":
    main()
