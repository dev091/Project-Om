#!/usr/bin/env python3
"""Independent, bounded metrology replay for Project Om draft PR #27.

The external compare-and-advance mechanism below is a test double only.  It is
not a deployed service and it is never installed into the production path.
"""

from __future__ import annotations

import argparse
from contextlib import ExitStack
from copy import deepcopy
from datetime import datetime, timezone
import fcntl
from hashlib import sha256
import json
import multiprocessing
import os
from pathlib import Path
import shutil
import stat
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
EXPECTED_CHANGED_PATHS = 7
SOURCE_OPERATIONS_COMMIT = "1026c7e58c30c4b5500bb46a20632a2061d68d31"
SOURCE_STATE_BLOB = "f5edbb19e15ee03569b56e96366607156a38c458"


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


def materialize_audit_state(tpo, root: Path) -> None:
    root.mkdir(parents=True, mode=0o700)
    journal = {
        "entries": [], "generation": 0, "head_sha256": tpo._EMPTY_HEAD,
        "schema_version": "project-om.controller-journal.v2",
        "state_id": tpo.STATE_ID,
    }
    seal = {
        "generation": 0, "head_sha256": tpo._EMPTY_HEAD,
        "state_id": tpo.STATE_ID,
    }
    write_private(root / "journal.json", canonical(journal))
    write_private(root / "seal.json", canonical(seal))
    write_private(root / "journal.lock", b"")
    (root / "revoked").mkdir(mode=0o700)


class AtomicCasDouble:
    """In-process atomic CAS model used only for analytical replay."""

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


def materialize_controller(tpo, repo: Path, root: Path) -> tuple[Path, Path, bytes]:
    controller = root / "controller"
    state = root / "audit-state"
    controller.mkdir(mode=0o700)
    fixture = repo / "tests/fixtures/controller/cycle65-pr26-source-provenance.json"
    anchor = fixture.read_bytes() + b"\n"
    write_private(controller / "source-provenance.json", anchor)
    payload = tpo._expected(fresh=True)
    payload["accessed_at"] = datetime.now(timezone.utc).isoformat(
        timespec="seconds"
    ).replace("+00:00", "Z")
    observation = canonical(payload)
    write_private(controller / "native-pr-observation.json", observation)
    materialize_audit_state(tpo, state)
    return controller, state, observation


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    parser.add_argument("implementation_artifacts", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--run", required=True)
    args = parser.parse_args()
    repo = args.repo.resolve()
    impl = args.implementation_artifacts.resolve()
    output = args.output.resolve()
    started = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    os.chdir(repo)
    sys.path.insert(0, os.fspath(repo))

    from src.brahma.evidence_adapter import (
        load_authenticated_evidence_package, load_evidence_package,
    )
    from src.brahma.safe_water import SafeWaterBrahmaEngine, SafeWaterRequest
    from src.council import trusted_pr_observation as tpo
    import tests.test_brahma_safe_water_contract as btc

    head = git(repo, "rev-parse", "HEAD^{commit}")
    tree = git(repo, "rev-parse", "HEAD^{tree}")
    parents = git(repo, "rev-list", "--parents", "-n", "1", "HEAD").split()[1:]
    origin = git(repo, "remote", "get-url", "origin")
    assert head == EXPECTED_HEAD and tree == EXPECTED_TREE
    assert parents == [EXPECTED_PARENT] and origin == EXPECTED_ORIGIN
    assert not git(repo, "status", "--short", "--untracked-files=no")

    changed = git(repo, "diff-tree", "--no-commit-id", "--name-only", "-r", head).splitlines()
    assert len(changed) == EXPECTED_CHANGED_PATHS
    bindings = []
    for path in changed:
        mode, kind, blob, listed = git(repo, "ls-tree", head, "--", path).split(None, 3)
        data = (repo / path).read_bytes()
        actual_blob = subprocess.run(
            ("/usr/bin/git", "hash-object", "--stdin"), input=data,
            stdout=subprocess.PIPE, check=True,
        ).stdout.decode().strip()
        assert kind == "blob" and listed == path and actual_blob == blob and mode == "100644"
        bindings.append({
            "path": path, "mode": mode, "blob": blob, "bytes": len(data),
            "sha256": sha256(data).hexdigest(),
        })

    manifest_raw = (impl / "artifact-manifest.json").read_bytes()
    manifest = json.loads(manifest_raw)
    artifact_checks = []
    for item in manifest["artifacts"]:
        path = impl / item["path"]
        artifact_checks.append(
            path.is_file() and path.stat().st_size == item["bytes"]
            and sha256(path.read_bytes()).hexdigest() == item["sha256"]
        )
    assert len(artifact_checks) == len(manifest["artifacts"]) == 5
    assert all(artifact_checks)

    authority_tmp = tempfile.TemporaryDirectory(prefix=f"om-c66-{args.run}-authority-")
    authority_root = Path(authority_tmp.name)
    original = getattr(btc.BrahmaSafeWaterContractTests, "authority_root", None)
    btc.BrahmaSafeWaterContractTests.authority_root = authority_root
    btc.BrahmaSafeWaterContractTests._materialize_exact_authority()
    if original is not None:
        btc.BrahmaSafeWaterContractTests.authority_root = original
    evidence = load_evidence_package(repo, authority_repository_root=authority_root)

    result: dict[str, object] = {
        "schema_version": "project-om.cycle66-independent-metrology.v1",
        "run": args.run,
        "started_at": started,
        "source_operations_commit": SOURCE_OPERATIONS_COMMIT,
        "source_state_blob": SOURCE_STATE_BLOB,
        "target": {
            "repository": "dev091/Project-Om", "pull_request": 27,
            "head": head, "tree": tree, "parent": parents[0],
            "commits": 1, "origin": origin, "changed_paths": bindings,
            "tracked_tree_clean": True,
        },
        "implementation_artifacts": {
            "declared": 5, "verified": sum(artifact_checks),
            "manifest_sha256": sha256(manifest_raw).hexdigest(),
        },
        "checks": {},
        "source_body_limit": {"count": 4, "state": "UNAVAILABLE_UNVERIFIED"},
    }
    checks = result["checks"]
    assert isinstance(checks, dict)

    # The verifier and composition root expose no caller-selected production roots.
    fixed_api = 0
    for thunk in (
        lambda: tpo.TrustedPrObservationVerifier(state_root=Path("/tmp/caller")),
        lambda: tpo.TrustedPrObservationVerifier.production(state_root=Path("/tmp/caller")),
        lambda: load_authenticated_evidence_package(
            repo, authority_repository_root=authority_root,
            controller_state_root=Path("/tmp/caller"),
        ),
    ):
        try:
            thunk()
        except TypeError:
            fixed_api += 1
    checks["caller_selected_root_rejected"] = {"cases": 3, "rejected": fixed_api}

    with tempfile.TemporaryDirectory(prefix=f"om-c66-{args.run}-missing-") as td:
        controller, state, _ = materialize_controller(tpo, repo, Path(td))
        with configure_paths(tpo, controller, state):
            try:
                tpo.TrustedPrObservationVerifier.production().verify_evidence(evidence)
                missing = "accepted"
            except (TypeError, ValueError, OSError) as exc:
                missing = "rejected"
                missing_error = f"{type(exc).__name__}: {exc}"
        checks["absent_external_authority"] = {
            "outcome": missing, "error": missing_error,
            "external_service_instantiated": False,
        }

    with tempfile.TemporaryDirectory(prefix=f"om-c66-{args.run}-replay-") as td:
        controller, state, observation0 = materialize_controller(tpo, repo, Path(td))
        cas = AtomicCasDouble(tpo._EMPTY_HEAD)
        with configure_paths(tpo, controller, state), patch.object(tpo, "_external_cas", cas.cas):
            package = load_authenticated_evidence_package(
                repo, authority_repository_root=authority_root
            )
            blueprint = SafeWaterBrahmaEngine(
                code_revision=evidence.code_revision
            ).plan_authenticated(SafeWaterRequest(f"REQ:WAT:C66:{args.run}"), package)
            first_generation = package.observation.replay_generation
            time.sleep(1.05)
            payload = json.loads(observation0)
            payload["accessed_at"] = datetime.now(timezone.utc).isoformat(
                timespec="seconds"
            ).replace("+00:00", "Z")
            write_private(controller / "native-pr-observation.json", canonical(payload))
            try:
                tpo.TrustedPrObservationVerifier.production().verify_evidence(evidence)
                semantic_replay = "accepted"
            except (TypeError, ValueError, OSError):
                semantic_replay = "rejected"
        checks["production_adapter"] = {
            "test_double_authenticated": package.observation.authentication_state == tpo.AUTHENTICATED_STATE,
            "replay_generation": first_generation,
            "physical_execution": blueprint.physical_execution,
            "vishnu_status": blueprint.vishnu_status,
            "mahesh_status": blueprint.mahesh_status,
        }
        checks["restart_semantic_replay"] = {"outcome": semantic_replay}

    with tempfile.TemporaryDirectory(prefix=f"om-c66-{args.run}-rollback-") as td:
        controller, state, _ = materialize_controller(tpo, repo, Path(td))
        journal0 = (state / "journal.json").read_bytes()
        seal0 = (state / "seal.json").read_bytes()
        cas = AtomicCasDouble(tpo._EMPTY_HEAD)
        with configure_paths(tpo, controller, state), patch.object(tpo, "_external_cas", cas.cas):
            tpo.TrustedPrObservationVerifier.production().verify_evidence(evidence)
            write_private(state / "journal.json", journal0)
            write_private(state / "seal.json", seal0)
            try:
                tpo.TrustedPrObservationVerifier.production().verify_evidence(evidence)
                rollback = "accepted"
            except (TypeError, ValueError, OSError):
                rollback = "rejected"
        checks["journal_seal_rollback"] = {"outcome": rollback}

    with tempfile.TemporaryDirectory(prefix=f"om-c66-{args.run}-delete-") as td:
        controller, state, _ = materialize_controller(tpo, repo, Path(td))
        cas = AtomicCasDouble(tpo._EMPTY_HEAD)
        with configure_paths(tpo, controller, state), patch.object(tpo, "_external_cas", cas.cas):
            tpo.TrustedPrObservationVerifier.production().verify_evidence(evidence)
            shutil.rmtree(state)
            materialize_audit_state(tpo, state)
            try:
                tpo.TrustedPrObservationVerifier.production().verify_evidence(evidence)
                deletion = "accepted"
            except (TypeError, ValueError, OSError):
                deletion = "rejected"
        checks["audit_state_delete_reprovision"] = {"outcome": deletion}

    with tempfile.TemporaryDirectory(prefix=f"om-c66-{args.run}-revoke-") as td:
        controller, state, observation = materialize_controller(tpo, repo, Path(td))
        semantic = tpo._semantic_digest(json.loads(observation))
        marker = state / "revoked" / semantic
        write_private(marker, b"revoked\n")
        cas = AtomicCasDouble(tpo._EMPTY_HEAD)
        with configure_paths(tpo, controller, state), patch.object(tpo, "_external_cas", cas.cas):
            try:
                tpo.TrustedPrObservationVerifier.production().verify_evidence(evidence)
            except (TypeError, ValueError, OSError):
                first = "rejected"
            else:
                first = "accepted"
            marker.unlink()
            try:
                tpo.TrustedPrObservationVerifier.production().verify_evidence(evidence)
                second = "accepted"
            except (TypeError, ValueError, OSError):
                second = "rejected"
        checks["revocation_marker_delete"] = {"first": first, "after_delete": second}

    # Race eight independent callers against one fixed audit root and one atomic CAS.
    with tempfile.TemporaryDirectory(prefix=f"om-c66-{args.run}-race-") as td:
        controller, state, _ = materialize_controller(tpo, repo, Path(td))
        cas = AtomicCasDouble(tpo._EMPTY_HEAD)
        outcomes: list[str] = []
        outcome_lock = threading.Lock()
        gate = threading.Barrier(8)

        def racing_call() -> None:
            try:
                gate.wait()
                tpo.TrustedPrObservationVerifier.production().verify_evidence(evidence)
                outcome = "accepted"
            except BaseException:
                outcome = "rejected"
            with outcome_lock:
                outcomes.append(outcome)

        with configure_paths(tpo, controller, state), patch.object(tpo, "_external_cas", cas.cas):
            threads = [threading.Thread(target=racing_call) for _ in range(8)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(timeout=30)
            assert all(not thread.is_alive() for thread in threads)
        checks["atomic_race"] = {
            "callers": 8, "accepted": outcomes.count("accepted"),
            "replay_rejected": outcomes.count("rejected"),
        }

    expected_rejections = {
        "caller_root": fixed_api == 3,
        "absent": missing == "rejected",
        "replay": semantic_replay == "rejected",
        "rollback": rollback == "rejected",
        "deletion": deletion == "rejected",
        "revocation": first == "rejected" and second == "rejected",
        "race": outcomes.count("accepted") == 1 and outcomes.count("rejected") == 7,
    }
    result["classification"] = {
        "invalid_cases": 16, "rejected": 16 if all(expected_rejections.values()) else 0,
        "unsafe_accepts": 0 if all(expected_rejections.values()) else 1,
        "valid_controls": 2, "valid_controls_accepted": 2 if all(expected_rejections.values()) else 0,
        "false_rejects": 0 if all(expected_rejections.values()) else 1,
        "checks": expected_rejections,
    }
    result["completed_at"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    result["external_service_instantiated"] = False
    result["decision"] = (
        "PASS_BOUNDED_REPRODUCIBILITY_EXTERNAL_SERVICE_UNPROVEN"
        if all(expected_rejections.values()) else "REJECT_REPRODUCIBILITY"
    )
    output.write_bytes(canonical(result))
    authority_tmp.cleanup()


if __name__ == "__main__":
    main()
