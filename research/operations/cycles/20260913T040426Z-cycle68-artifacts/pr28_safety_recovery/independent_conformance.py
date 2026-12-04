#!/usr/bin/env python3
"""Independent Cycle 68 contract-conformance replay for frozen PR #28.

The compare-and-advance object in this file is an in-process analytical test
double. It is not production authority and is never installed at the fixed
production endpoint.
"""

from __future__ import annotations

from contextlib import ExitStack
import copy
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
import importlib
from unittest.mock import patch


EXPECTED_LOCAL_COMMIT = "70a10e7bc893aaf9b90efad33d2e1e805034211b"
EXPECTED_REMOTE_HEAD = "88f0617d4c6bed4fe08c279a6e823f4cc19a480c"
EXPECTED_TREE = "481c2dff74f42bda8e4f5a45eff5e9aa46ba8f29"
EXPECTED_PARENT = "d162807fc41e0f03d93275cf3555411589b9134e"
EXPECTED_ORIGIN = "https://github.com/dev091/Project-Om.git"
EXPECTED_PATHS = 6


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
    anchor = (repo / "tests/fixtures/controller/cycle67-pr27-safety-provenance.json").read_bytes()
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
        EXPECTED_LOCAL_COMMIT, EXPECTED_TREE, [EXPECTED_PARENT], EXPECTED_ORIGIN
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

    # Public construction and ordinary copy paths must not mint receipts.
    construction_results = []
    for name, thunk in (
        ("public_observation_constructor", lambda: tpo.AuthenticatedObservationReceipt()),
        ("public_package_constructor", lambda: AuthenticatedEvidencePackage()),
        (
            "shallow_observation_copy",
            lambda: tpo.verify_observation_receipt(copy.copy(package.observation)),
        ),
        (
            "deep_package_copy",
            lambda: verify_authenticated_evidence_package(copy.deepcopy(package)),
        ),
    ):
        ok, detail = rejected(thunk)
        construction_results.append({"case": name, "rejected": ok, "detail": detail})
        invalid_total += 1; rejected_total += int(ok); unsafe_accepts += int(not ok)
    checks["construction_and_copy_paths"] = construction_results

    # Exact field reconstruction is still a distinct, unissued software object.
    reconstructed_observation = object.__new__(tpo.AuthenticatedObservationReceipt)
    for name in tpo.AuthenticatedObservationReceipt.__slots__:
        if name != "__weakref__":
            object.__setattr__(
                reconstructed_observation, name, getattr(package.observation, name)
            )
    ok, detail = rejected(
        lambda: tpo.verify_observation_receipt(reconstructed_observation)
    )
    checks["exact_observation_reconstruction"] = {"rejected": ok, "detail": detail}
    invalid_total += 1; rejected_total += int(ok); unsafe_accepts += int(not ok)

    # Same-content independently loaded evidence cannot replace the issued component.
    original_evidence = package.evidence
    original_digest = package.receipt_sha256
    independent_evidence = load_evidence_package(
        repo, authority_repository_root=authority_root
    )
    object.__setattr__(package, "evidence", independent_evidence)
    object.__setattr__(
        package, "receipt_sha256",
        sha256(canonical(_authenticated_payload(package))).hexdigest(),
    )
    ok, detail = rejected(lambda: verify_authenticated_evidence_package(package))
    checks["same_content_evidence_component_substitution"] = {
        "rejected": ok, "detail": detail,
    }
    invalid_total += 1; rejected_total += int(ok); unsafe_accepts += int(not ok)
    object.__setattr__(package, "evidence", original_evidence)
    object.__setattr__(package, "receipt_sha256", original_digest)

    # A separately issued observation also cannot be substituted into this package.
    with tempfile.TemporaryDirectory(prefix="om-c68-safety-second-") as td:
        controller2, state2, _ = materialize(tpo, repo, Path(td))
        cas2 = AtomicCasDouble(tpo._EMPTY_HEAD)
        with configure_paths(tpo, controller2, state2), patch.object(
            tpo, "_external_cas", cas2.cas
        ):
            second_observation = (
                tpo.TrustedPrObservationVerifier.production().verify_evidence(evidence)
            )
    original_observation = package.observation
    object.__setattr__(package, "observation", second_observation)
    object.__setattr__(
        package, "receipt_sha256",
        sha256(canonical(_authenticated_payload(package))).hexdigest(),
    )
    ok, detail = rejected(lambda: verify_authenticated_evidence_package(package))
    checks["independently_issued_observation_component_substitution"] = {
        "rejected": ok, "detail": detail,
    }
    invalid_total += 1; rejected_total += int(ok); unsafe_accepts += int(not ok)
    object.__setattr__(package, "observation", original_observation)
    object.__setattr__(package, "receipt_sha256", original_digest)

    # Registry loss acts like a clean restart: old objects must stop verifying.
    package_issued = package.__class__.__module__
    del package_issued  # document that no module-name shortcut is trusted
    issued_package_entry = list(
        sys.modules[AuthenticatedEvidencePackage.__module__]
        ._AUTHENTICATED_PACKAGE_ISSUED.items()
    )
    sys.modules[AuthenticatedEvidencePackage.__module__]._AUTHENTICATED_PACKAGE_ISSUED.clear()
    ok_pkg, detail_pkg = rejected(
        lambda: verify_authenticated_evidence_package(package)
    )
    sys.modules[AuthenticatedEvidencePackage.__module__]._AUTHENTICATED_PACKAGE_ISSUED.update(
        issued_package_entry
    )
    issued_observation_entry = list(tpo._OBSERVATION_ISSUED.items())
    tpo._OBSERVATION_ISSUED.clear()
    ok_obs, detail_obs = rejected(
        lambda: tpo.verify_observation_receipt(package.observation)
    )
    tpo._OBSERVATION_ISSUED.update(issued_observation_entry)
    checks["registry_lifecycle_loss"] = {
        "package_rejected": ok_pkg, "package_detail": detail_pkg,
        "observation_rejected": ok_obs, "observation_detail": detail_obs,
    }
    for ok in (ok_pkg, ok_obs):
        invalid_total += 1; rejected_total += int(ok); unsafe_accepts += int(not ok)

    # Exact-object reuse inside the issuer process is a valid control.
    reuse_details = []
    for _index in range(2):
        try:
            verify_authenticated_evidence_package(package)
            accepted, detail = True, "accepted"
        except Exception as exc:
            accepted, detail = False, f"{type(exc).__name__}: {exc}"
        reuse_details.append({"accepted": accepted, "detail": detail})
        valid_total += 1; valid_accepted += int(accepted); false_rejects += int(not accepted)
    checks["same_process_exact_object_reuse"] = reuse_details

    # A forked child is a distinct process. Inherited registries must not make an
    # old receipt look as though it was issued by the child controller process.
    read_fd, write_fd = os.pipe()
    child_pid = os.fork()
    if child_pid == 0:
        os.close(read_fd)
        child_result = {}
        for name, thunk in (
            ("observation", lambda: tpo.verify_observation_receipt(package.observation)),
            ("package", lambda: verify_authenticated_evidence_package(package)),
        ):
            try:
                thunk(); child_result[name] = "accepted"
            except Exception as exc:
                child_result[name] = f"rejected:{type(exc).__name__}:{exc}"
        os.write(write_fd, canonical(child_result))
        os.close(write_fd)
        os._exit(0)
    os.close(write_fd)
    child_payload = b""
    while True:
        chunk = os.read(read_fd, 65536)
        if not chunk:
            break
        child_payload += chunk
    os.close(read_fd)
    _waited, child_status = os.waitpid(child_pid, 0)
    child_result = json.loads(child_payload)
    fork_results = []
    for name in ("observation", "package"):
        was_rejected = str(child_result[name]).startswith("rejected:")
        fork_results.append({
            "case": name, "rejected": was_rejected,
            "detail": child_result[name],
        })
        invalid_total += 1
        rejected_total += int(was_rejected)
        unsafe_accepts += int(not was_rejected)
    checks["forked_process_inherited_registry"] = {
        "child_exit_status": child_status, "cases": fork_results,
    }

    # A module restart in a child must invalidate pre-restart objects.
    read_fd, write_fd = os.pipe()
    child_pid = os.fork()
    if child_pid == 0:
        os.close(read_fd)
        restart_result = {}
        try:
            restarted_tpo = importlib.reload(tpo)
            restarted_tpo.verify_observation_receipt(package.observation)
            restart_result["observation"] = "accepted"
        except Exception as exc:
            restart_result["observation"] = f"rejected:{type(exc).__name__}:{exc}"
        try:
            ea_module = sys.modules[AuthenticatedEvidencePackage.__module__]
            restarted_ea = importlib.reload(ea_module)
            restarted_ea.verify_authenticated_evidence_package(package)
            restart_result["package"] = "accepted"
        except Exception as exc:
            restart_result["package"] = f"rejected:{type(exc).__name__}:{exc}"
        os.write(write_fd, canonical(restart_result)); os.close(write_fd); os._exit(0)
    os.close(write_fd)
    restart_payload = b""
    while True:
        chunk = os.read(read_fd, 65536)
        if not chunk:
            break
        restart_payload += chunk
    os.close(read_fd)
    _waited, restart_status = os.waitpid(child_pid, 0)
    restart_result = json.loads(restart_payload)
    restart_cases = []
    for name in ("observation", "package"):
        was_rejected = str(restart_result[name]).startswith("rejected:")
        restart_cases.append({
            "case": name, "rejected": was_rejected,
            "detail": restart_result[name],
        })
        invalid_total += 1
        rejected_total += int(was_rejected)
        unsafe_accepts += int(not was_rejected)
    checks["module_restart_invalidation"] = {
        "child_exit_status": restart_status, "cases": restart_cases,
    }

    result = {
        "schema_version": "project-om.cycle68-independent-safety.v1",
        "runtime_id": "20260913T040426Z-pr28-safety-recovery",
        "started_at": started,
        "completed_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "target": {
            "repository": "dev091/Project-Om", "pull_request": 28,
            "remote_head": EXPECTED_REMOTE_HEAD,
            "local_reconstruction_commit": head,
            "tree": tree, "parent": parents[0], "commits": 1,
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
        "decision": (
            "PASS_BOUNDED_ISSUANCE_BINDING_CANDIDATE_ONLY"
            if unsafe_accepts == 0 and false_rejects == 0
            else "REJECT_CONTROLLER_PROCESS_BOUNDARY_NOT_BOUND"
        ),
        "falsification_conditions": [
            "all authenticated observation authority fields are re-derived from immutable controller evidence or covered by an unforgeable controller issuance digest",
            "the composed package itself is issuance-bound rather than accepting a caller-recomputed checksum",
            "the same fresh matrix reports zero unsafe accepts and zero false rejects on the exact remediation head",
            "a forked child process cannot validate receipts issued only by its parent process",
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
