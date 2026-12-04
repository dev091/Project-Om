#!/usr/bin/env python3
"""Independent exact-head replay for Project Om PR #26.

This harness intentionally adds state rollback and provisioned-root-switch
checks that are not inferred from the candidate's implementation report.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
import multiprocessing
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


NOW = datetime(2026, 9, 13, 1, 0, tzinfo=timezone.utc)
EXPECTED_HEAD = "c4e7964ff6f9f120e3d10a5eeb5e2b80122e3a6e"
EXPECTED_TREE = "e947fbc6b3fde525bfaa475831ab52b65df54c37"
EXPECTED_PARENT = "fdaa0f56a02fcbad330c4a1c5e3ac3e80382be24"


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode() + b"\n"


def run_git(root: Path, *args: str) -> str:
    return subprocess.run(
        ("/usr/bin/git", "-C", str(root), *args), check=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    ).stdout.strip()


def provision(tpo, root: Path) -> None:
    root.mkdir(mode=0o700)
    anchor, journal, seal = tpo.controller_state_bootstrap_payloads()
    for name, content in (("anchor.json", anchor), ("journal.json", journal),
                          ("seal.json", seal), ("journal.lock", b"")):
        path = root / name
        path.write_bytes(content)
        path.chmod(0o600)
    (root / "revoked").mkdir(mode=0o700)


def worker_verify(repo: str, anchor_bytes: bytes, state: str, local: dict,
                  observation_bytes: bytes, gate, queue) -> None:
    os.chdir(repo)
    from src.council import trusted_pr_observation as tpo
    try:
        gate.wait()
        anchor = tpo.load_controller_anchor(anchor_bytes)
        receipt = tpo.TrustedPrObservationVerifier(
            anchor=anchor, state_root=Path(state)
        ).verify(observation_bytes, local=local, now=NOW)
        queue.put({"outcome": "accepted", "generation": receipt.replay_generation})
    except BaseException as exc:
        queue.put({"outcome": "rejected", "error": type(exc).__name__})


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    parser.add_argument("implementation_artifacts", type=Path)
    args = parser.parse_args()
    repo = args.repo.resolve()
    impl = args.implementation_artifacts.resolve()
    os.chdir(repo)

    from src.brahma.evidence_adapter import (
        load_authenticated_evidence_package, load_evidence_package,
        local_comparison_tuple,
    )
    from src.brahma.safe_water import SafeWaterBrahmaEngine, SafeWaterRequest
    from src.council import trusted_pr_observation as tpo
    import tests.test_brahma_safe_water_contract as btc

    result: dict[str, object] = {
        "schema_version": "project-om.cycle65-independent-metrology.v1",
        "runtime_id": "20260913T005517Z-pr26-metrology-replay",
        "started_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "target": {}, "matrices": {}, "state_checks": {},
        "implementation_artifacts": {}, "source_body_limit": {
            "count": 4, "state": "UNAVAILABLE_UNVERIFIED"
        },
    }

    head = run_git(repo, "rev-parse", "HEAD")
    tree = run_git(repo, "rev-parse", "HEAD^{tree}")
    parents = run_git(repo, "rev-list", "--parents", "-n", "1", "HEAD").split()[1:]
    origin = run_git(repo, "remote", "get-url", "origin")
    assert head == EXPECTED_HEAD and tree == EXPECTED_TREE
    assert parents == [EXPECTED_PARENT]
    assert origin == "https://github.com/dev091/Project-Om.git"

    changed = run_git(repo, "diff-tree", "--no-commit-id", "--name-only", "-r", head).splitlines()
    bindings = []
    for path in changed:
        row = run_git(repo, "ls-tree", head, "--", path).split(None, 3)
        mode, kind, blob, listed_path = row
        data = (repo / path).read_bytes()
        assert kind == "blob" and listed_path == path
        assert subprocess.run(
            ("/usr/bin/git", "-C", str(repo), "hash-object", "--stdin"),
            input=data, stdout=subprocess.PIPE, check=True,
        ).stdout.decode().strip() == blob
        bindings.append({"path": path, "mode": mode, "blob": blob,
                         "bytes": len(data), "sha256": sha256(data).hexdigest()})
    assert len(bindings) == 8 and all(row["mode"] == "100644" for row in bindings)
    result["target"] = {"head": head, "tree": tree, "parent": parents[0],
                        "commits": 1, "changed_paths": bindings,
                        "origin": origin,
                        "tracked_tree_clean": not bool(run_git(
                            repo, "status", "--short", "--untracked-files=no"
                        ))}

    manifest = json.loads((impl / "artifact-manifest.json").read_text())
    checks = []
    for entry in manifest["artifacts"]:
        path = impl / entry["path"]
        checks.append(path.is_file() and path.stat().st_size == entry["bytes"] and
                      sha256(path.read_bytes()).hexdigest() == entry["sha256"])
    result["implementation_artifacts"] = {
        "declared": manifest["artifact_count"], "checked": len(checks),
        "verified": sum(checks), "all_verified": all(checks),
        "manifest_sha256": sha256((impl / "artifact-manifest.json").read_bytes()).hexdigest(),
    }

    anchor_bytes = (repo / "tests/fixtures/controller/cycle64-pr25-source-provenance.json").read_bytes()
    anchor = tpo.load_controller_anchor(anchor_bytes)
    assert len(anchor_bytes) == 1796
    assert sha256(anchor_bytes).hexdigest() == "ce1f7516508fe726e31287df8cd6b27d0091468b4c16e0ab087b566e443d3963"
    anchor_payload = json.loads(anchor_bytes)
    observation = deepcopy(anchor_payload)
    observation["schema_version"] = tpo.OBSERVATION_SCHEMA
    observation["accessed_at"] = "2026-09-13T00:59:00Z"
    observation_bytes = canonical(observation)

    authority_tmp = tempfile.TemporaryDirectory(prefix="project-om-c65-metro-authority-")
    authority_root = Path(authority_tmp.name)
    original = getattr(btc.BrahmaSafeWaterContractTests, "authority_root", None)
    btc.BrahmaSafeWaterContractTests.authority_root = authority_root
    btc.BrahmaSafeWaterContractTests._materialize_exact_authority()
    if original is not None:
        btc.BrahmaSafeWaterContractTests.authority_root = original
    evidence = load_evidence_package(repo, authority_repository_root=authority_root)
    local = local_comparison_tuple(evidence)

    def classify(mutator, mode: str) -> str:
        with tempfile.TemporaryDirectory(prefix="project-om-c65-metro-case-") as td:
            state = Path(td) / "state"
            provision(tpo, state)
            verifier = tpo.TrustedPrObservationVerifier(anchor=anchor, state_root=state)
            payload = deepcopy(observation)
            local_case = deepcopy(local)
            raw = observation_bytes
            if mode == "payload":
                mutator(payload); raw = canonical(payload)
            elif mode == "raw":
                raw = mutator(raw)
            elif mode == "local":
                mutator(local_case)
            try:
                verifier.verify(raw, local=local_case, now=NOW)
                return "accepted"
            except (TypeError, ValueError, OSError):
                return "rejected"

    cycle63 = [
        (lambda p: p.__setitem__("authenticated", True), "payload"),
        (lambda p: p.__setitem__("pull_request", 24), "payload"),
        (lambda p: p.__setitem__("pull_request", 0), "payload"),
        (lambda p: p.__setitem__("pull_request", -1), "payload"),
        (lambda p: p.__setitem__("pull_request", 999999), "payload"),
        (lambda p: p.__setitem__("repository_id", 1), "payload"),
        (lambda p: p.__setitem__("repository_id", 0), "payload"),
        (lambda p: p.__setitem__("connector", ""), "payload"),
        (lambda p: p.__setitem__("connector", {"caller": True}), "payload"),
        (lambda p: p.__setitem__("connector", "caller"), "payload"),
        (lambda p: p.__setitem__("schema_version", "caller.v1"), "payload"),
        (lambda p: p.__setitem__("ci_claim", "PASS"), "payload"),
        (lambda raw: raw.replace(b'{"accessed_at":', b'{"accessed_at":"x","accessed_at":', 1), "raw"),
        (lambda x: x.__setitem__("authentication_state", tpo.AUTHENTICATED_STATE), "local"),
        (lambda p: p.__setitem__("state", "closed"), "payload"),
        (lambda p: p.__setitem__("draft", False), "payload"),
        (lambda p: p.__setitem__("merged", True), "payload"),
        (lambda p: p.__setitem__("repository", "attacker/Project-Om"), "payload"),
        (lambda p: p.__setitem__("head", "1" * 40), "payload"),
        (lambda p: p.__setitem__("tree", "2" * 40), "payload"),
        (lambda p: p.__setitem__("parent", "3" * 40), "payload"),
        (lambda p: p["changed_path_blobs"][0].__setitem__(1, "100755"), "payload"),
        (lambda p: p["changed_path_blobs"][0].__setitem__(2, "4" * 40), "payload"),
        (lambda p: p["changed_path_blobs"][0].__setitem__(3, 127.0), "payload"),
        (lambda p: p.__setitem__("accessed_at", "2026-09-13T00:00:00Z"), "payload"),
        (lambda p: p.__setitem__("accessed_at", "2026-09-13T01:01:00Z"), "payload"),
        (lambda p: p.__setitem__("repository_id", True), "payload"),
        (lambda p: p.__setitem__("pull_request", True), "payload"),
        (lambda p: p.__setitem__("commits", 1.0), "payload"),
        (lambda p: p.__setitem__("changed_files", 7.0), "payload"),
        (lambda p: p.__setitem__("repository_id", str(tpo.REPOSITORY_ID)), "payload"),
        (lambda p: p.__setitem__("pull_request", str(tpo.PULL_REQUEST)), "payload"),
        (lambda p: p["source_body_limit"].__setitem__("count", 4.0), "payload"),
        (lambda p: p.__setitem__("connector_sources", ["https://example.invalid"]), "payload"),
        (lambda p: p.pop("source_body_limit"), "payload"),
        (lambda raw: raw + b" ", "raw"),
    ]
    c63_out = [classify(fn, mode) for fn, mode in cycle63]
    result["matrices"]["cycle63"] = {"cases": 36, "rejected": c63_out.count("rejected"),
                                               "unsafe_accepts": c63_out.count("accepted")}

    cycle64 = [
        lambda p: p.__setitem__("self_issued_signature", "accepted"),
        lambda p: p.__setitem__("runtime_pin", "attacker"),
        lambda p: p.__setitem__("repository", "attacker/Project-Om"),
        lambda p: p.__setitem__("repository_id", 1),
        lambda p: p.__setitem__("pull_request", 24),
        lambda p: p.__setitem__("head", "1" * 40),
        lambda p: p.__setitem__("tree", "2" * 40),
        lambda p: p.__setitem__("parent", "3" * 40),
        lambda p: p.__setitem__("commits", 1.0),
        lambda p: p.__setitem__("changed_files", 7.0),
        lambda p: p["changed_path_blobs"][0].__setitem__(1, "100755"),
        lambda p: p["changed_path_blobs"][0].__setitem__(1, "120000"),
        lambda p: p["changed_path_blobs"][0].__setitem__(2, "5" * 40),
        lambda p: p.__setitem__("connector_sources", ["https://example.invalid"]),
        lambda p: p.__setitem__("connector", "caller"),
        lambda p: p.__setitem__("ci_claim", "PASS"),
        lambda p: p.__setitem__("repository_id", True),
        lambda p: p.__setitem__("pull_request", True),
        lambda p: p.__setitem__("repository_id", str(tpo.REPOSITORY_ID)),
        lambda p: p.__setitem__("pull_request", str(tpo.PULL_REQUEST)),
        lambda p: p.__setitem__("accessed_at", "2026-09-13T00:00:00Z"),
        lambda p: p.__setitem__("accessed_at", "2026-09-13T01:01:00Z"),
        lambda p: p.__setitem__("authenticated", True),
        lambda p: p.pop("ci_claim"),
    ]
    c64_out = [classify(fn, "payload") for fn in cycle64]
    c64_raw = [
        lambda raw: raw.replace(b'{"accessed_at":', b'{"accessed_at":"x","accessed_at":', 1),
        lambda raw: raw.replace(b'"changed_files":', b'"changed_files":0,"changed_files":', 1),
        lambda raw: raw + b" ", lambda _raw: b"not-json\n",
        lambda raw: raw.replace(b'"repository_id":1362058380', b'"repository_id":1'),
        lambda raw: raw.replace(tpo.HEAD_REVISION.encode(), b"9" * 40),
    ]
    c64_out.extend(classify(fn, "raw") for fn in c64_raw)

    # The six state-specific historical cases are tested explicitly.
    historical_state = []
    with tempfile.TemporaryDirectory(prefix="project-om-c65-metro-hist-") as td:
        state = Path(td) / "state"; provision(tpo, state)
        v = tpo.TrustedPrObservationVerifier(anchor=anchor, state_root=state)
        v.verify(observation_bytes, local=deepcopy(local), now=NOW)
        try: v.verify(observation_bytes, local=deepcopy(local), now=NOW); historical_state.append("accepted")
        except (ValueError, OSError): historical_state.append("rejected")
    with tempfile.TemporaryDirectory(prefix="project-om-c65-metro-hist-") as td:
        state = Path(td) / "state"; provision(tpo, state)
        v = tpo.TrustedPrObservationVerifier(anchor=anchor, state_root=state)
        v.verify(observation_bytes, local=deepcopy(local), now=NOW)
        (state / "journal.json").unlink()
        try: v.verify(observation_bytes, local=deepcopy(local), now=NOW); historical_state.append("accepted")
        except (ValueError, OSError): historical_state.append("rejected")
    with tempfile.TemporaryDirectory(prefix="project-om-c65-metro-hist-") as td:
        other = Path(td) / "other"; other.mkdir(mode=0o700)
        try: tpo.TrustedPrObservationVerifier(anchor=anchor, state_root=other).verify(observation_bytes, local=deepcopy(local), now=NOW); historical_state.append("accepted")
        except (ValueError, OSError): historical_state.append("rejected")
    with tempfile.TemporaryDirectory(prefix="project-om-c65-metro-hist-") as td:
        state = Path(td) / "state"; provision(tpo, state)
        digest = sha256(observation_bytes).hexdigest(); marker = state / "revoked" / digest
        marker.write_text("revoked\n"); marker.chmod(0o600)
        v = tpo.TrustedPrObservationVerifier(anchor=anchor, state_root=state)
        try: v.verify(observation_bytes, local=deepcopy(local), now=NOW)
        except ValueError: pass
        marker.unlink()
        try: v.verify(observation_bytes, local=deepcopy(local), now=NOW); historical_state.append("accepted")
        except ValueError: historical_state.append("rejected")
    with tempfile.TemporaryDirectory(prefix="project-om-c65-metro-hist-") as td:
        actual = Path(td) / "actual"; provision(tpo, actual)
        linked = Path(td) / "linked"; linked.symlink_to(actual, target_is_directory=True)
        try: tpo.TrustedPrObservationVerifier(anchor=anchor, state_root=linked).verify(observation_bytes, local=deepcopy(local), now=NOW); historical_state.append("accepted")
        except (ValueError, OSError): historical_state.append("rejected")
    historical_state.append(classify(lambda x: x.__setitem__("authentication_state", tpo.AUTHENTICATED_STATE), "local"))
    c64_out.extend(historical_state)
    for name, outcome in zip((
        "same_root_replay", "journal_deletion", "unprovisioned_root_switch",
        "revocation_marker_deletion", "ancestor_symlink", "local_status_promotion",
    ), historical_state):
        result["state_checks"][name] = {"outcome": outcome}
    result["matrices"]["cycle64"] = {"cases": 36, "rejected": c64_out.count("rejected"),
                                               "unsafe_accepts": c64_out.count("accepted")}

    # Valid native control and production adapter wiring.
    with tempfile.TemporaryDirectory(prefix="project-om-c65-metro-native-") as td:
        state = Path(td) / "state"; provision(tpo, state)
        receipt = tpo.TrustedPrObservationVerifier(anchor=anchor, state_root=state).verify(
            observation_bytes, local=deepcopy(local), now=NOW)
        result["state_checks"]["native_control"] = {
            "valid": 1, "accepted": int(receipt.authentication_state == tpo.AUTHENTICATED_STATE),
            "generation": receipt.replay_generation,
        }
    with tempfile.TemporaryDirectory(prefix="project-om-c65-metro-adapter-") as td:
        state = Path(td) / "state"; provision(tpo, state)
        package = load_authenticated_evidence_package(
            repo, authority_repository_root=authority_root,
            controller_anchor_bytes=anchor_bytes,
            native_connector_observation_bytes=observation_bytes,
            controller_state_root=state, now=NOW,
        )
        blueprint = SafeWaterBrahmaEngine(code_revision=local["revision"]).plan_authenticated(
            SafeWaterRequest("REQ:WAT:C65:METRO"), package
        )
        result["state_checks"]["production_adapter"] = {
            "authenticated": package.observation.authentication_state == tpo.AUTHENTICATED_STATE,
            "physical_execution": blueprint.physical_execution,
            "vishnu_status": blueprint.vishnu_status,
            "mahesh_status": blueprint.mahesh_status,
        }

    # Restart replay in a separate process.
    with tempfile.TemporaryDirectory(prefix="project-om-c65-metro-restart-") as td:
        state = Path(td) / "state"; provision(tpo, state)
        tpo.TrustedPrObservationVerifier(anchor=anchor, state_root=state).verify(
            observation_bytes, local=deepcopy(local), now=NOW)
        ctx = multiprocessing.get_context("fork"); q = ctx.Queue(); gate = ctx.Event(); gate.set()
        proc = ctx.Process(target=worker_verify, args=(str(repo), anchor_bytes, str(state),
                           deepcopy(local), observation_bytes, gate, q)); proc.start(); proc.join(15)
        outcome = q.get(timeout=2)
        result["state_checks"]["restart_replay"] = outcome

    # Eight-process atomic race.
    with tempfile.TemporaryDirectory(prefix="project-om-c65-metro-race-") as td:
        state = Path(td) / "state"; provision(tpo, state)
        ctx = multiprocessing.get_context("fork"); q = ctx.Queue(); gate = ctx.Event()
        procs = [ctx.Process(target=worker_verify, args=(str(repo), anchor_bytes, str(state),
                 deepcopy(local), observation_bytes, gate, q)) for _ in range(8)]
        for proc in procs: proc.start()
        gate.set()
        for proc in procs: proc.join(15)
        outcomes = [q.get(timeout=2) for _ in procs]
        result["state_checks"]["atomic_race"] = {
            "processes": 8, "accepted": sum(x["outcome"] == "accepted" for x in outcomes),
            "rejected": sum(x["outcome"] == "rejected" for x in outcomes),
        }

    # Independent falsification: restoring the public deterministic empty state.
    with tempfile.TemporaryDirectory(prefix="project-om-c65-metro-rollback-") as td:
        state = Path(td) / "state"; provision(tpo, state)
        initial_journal = (state / "journal.json").read_bytes()
        initial_seal = (state / "seal.json").read_bytes()
        tpo.TrustedPrObservationVerifier(anchor=anchor, state_root=state).verify(
            observation_bytes, local=deepcopy(local), now=NOW)
        (state / "journal.json").write_bytes(initial_journal); (state / "journal.json").chmod(0o600)
        (state / "seal.json").write_bytes(initial_seal); (state / "seal.json").chmod(0o600)
        try:
            replay = tpo.TrustedPrObservationVerifier(anchor=anchor, state_root=state).verify(
                observation_bytes, local=deepcopy(local), now=NOW)
            result["state_checks"]["coordinated_rollback"] = {
                "outcome": "unsafe_accepted", "generation": replay.replay_generation}
        except (ValueError, OSError) as exc:
            result["state_checks"]["coordinated_rollback"] = {"outcome": "rejected", "error": type(exc).__name__}

    # Independent falsification: caller provisions a second absolute state root.
    with tempfile.TemporaryDirectory(prefix="project-om-c65-metro-root-switch-") as td:
        first = Path(td) / "first"; second = Path(td) / "second"
        provision(tpo, first); provision(tpo, second)
        tpo.TrustedPrObservationVerifier(anchor=anchor, state_root=first).verify(
            observation_bytes, local=deepcopy(local), now=NOW)
        try:
            replay = tpo.TrustedPrObservationVerifier(anchor=anchor, state_root=second).verify(
                observation_bytes, local=deepcopy(local), now=NOW)
            result["state_checks"]["provisioned_root_switch"] = {
                "outcome": "unsafe_accepted", "generation": replay.replay_generation}
        except (ValueError, OSError) as exc:
            result["state_checks"]["provisioned_root_switch"] = {"outcome": "rejected", "error": type(exc).__name__}

    result["new_state_attacks"] = {
        "cases": 2,
        "rejected": sum(result["state_checks"][key]["outcome"] == "rejected"
                        for key in ("coordinated_rollback", "provisioned_root_switch")),
        "unsafe_accepts": sum(result["state_checks"][key]["outcome"] == "unsafe_accepted"
                              for key in ("coordinated_rollback", "provisioned_root_switch")),
    }
    result["completed_at"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    result["decision"] = (
        "REJECT_BOUNDED_REPRODUCIBILITY_STATE_ROLLBACK"
        if result["new_state_attacks"]["unsafe_accepts"] else
        "PASS_BOUNDED_EXACT_HEAD_REPRODUCIBILITY"
    )
    print(json.dumps(result, indent=2, sort_keys=True))
    authority_tmp.cleanup()


if __name__ == "__main__":
    main()
