#!/usr/bin/env python3
"""Fresh Cycle 69 process-lifecycle challenge for exact PR #29.

The atomic compare-and-advance implementation used here is an in-process test
double. It is not an external authority and is never installed at the fixed
production endpoint.
"""

from __future__ import annotations

from contextlib import ExitStack
from datetime import datetime, timezone
import gc
import importlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
from unittest.mock import patch


EXPECTED_TREE = "a04dfcd2a47b10b0bd5d232f5a9bb644859fb906"
EXPECTED_PARENT = "88f0617d4c6bed4fe08c279a6e823f4cc19a480c"
RUNTIME_ID = "20260913T050446Z-pr29-safety-recovery"


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode() + b"\n"


def write_private(path: Path, data: bytes) -> None:
    path.write_bytes(data)
    path.chmod(0o600)


class AtomicCasDouble:
    """Test-only atomic state model; never production authority."""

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


def materialize(tpo, repo: Path, root: Path) -> tuple[Path, Path]:
    controller = root / "controller"
    state = root / "audit-state"
    controller.mkdir(mode=0o700)
    state.mkdir(mode=0o700)
    anchor = (repo / "tests/fixtures/controller/cycle68-pr28-safety-provenance.json").read_bytes()
    write_private(controller / "source-provenance.json", anchor)
    payload = tpo._expected(fresh=True)
    payload["accessed_at"] = datetime.now(timezone.utc).isoformat(
        timespec="seconds"
    ).replace("+00:00", "Z")
    write_private(controller / "native-pr-observation.json", canonical(payload))
    journal = {
        "entries": [], "generation": 0, "head_sha256": tpo._EMPTY_HEAD,
        "schema_version": "project-om.controller-journal.v2", "state_id": tpo.STATE_ID,
    }
    seal = {"generation": 0, "head_sha256": tpo._EMPTY_HEAD, "state_id": tpo.STATE_ID}
    write_private(state / "journal.json", canonical(journal))
    write_private(state / "seal.json", canonical(seal))
    write_private(state / "journal.lock", b"")
    (state / "revoked").mkdir(mode=0o700)
    return controller, state


def setup(repo: Path):
    from src.brahma.evidence_adapter import load_evidence_package
    from src.council import trusted_pr_observation as tpo
    import tests.test_brahma_safe_water_contract as btc

    authority_tmp = tempfile.TemporaryDirectory(prefix="om-c69-fresh-authority-")
    authority_root = Path(authority_tmp.name)
    old = getattr(btc.BrahmaSafeWaterContractTests, "authority_root", None)
    btc.BrahmaSafeWaterContractTests.authority_root = authority_root
    btc.BrahmaSafeWaterContractTests._materialize_exact_authority()
    if old is not None:
        btc.BrahmaSafeWaterContractTests.authority_root = old
    evidence = load_evidence_package(repo, authority_repository_root=authority_root)
    return tpo, authority_tmp, authority_root, evidence


def issue(repo: Path, tpo, authority_root: Path, evidence, root: Path):
    from src.brahma.evidence_adapter import load_authenticated_evidence_package

    controller, state = materialize(tpo, repo, root)
    cas = AtomicCasDouble(tpo._EMPTY_HEAD)
    stack = configure_paths(tpo, controller, state)
    stack.enter_context(patch.object(tpo, "_external_cas", cas.cas))
    package = load_authenticated_evidence_package(
        repo, authority_repository_root=authority_root
    )
    return stack, package


def verdict(thunk) -> dict[str, object]:
    try:
        thunk()
    except Exception as exc:
        return {"rejected": True, "detail": f"{type(exc).__name__}: {exc}"}
    return {"rejected": False, "detail": "accepted"}


def read_child(read_fd: int, child_pid: int) -> tuple[dict[str, object], int]:
    payload = bytearray()
    while True:
        chunk = os.read(read_fd, 65536)
        if not chunk:
            break
        payload.extend(chunk)
    os.close(read_fd)
    waited, status = os.waitpid(child_pid, 0)
    if waited != child_pid:
        raise RuntimeError("waited for unexpected child")
    return json.loads(payload), status


def fallback_mode(repo: Path) -> int:
    """Import with register_at_fork absent; the PID binding must still reject."""

    if hasattr(os, "register_at_fork"):
        delattr(os, "register_at_fork")
    os.chdir(repo)
    sys.path.insert(0, os.fspath(repo))
    from src.brahma.evidence_adapter import verify_authenticated_evidence_package
    from src.council import trusted_pr_observation as tpo

    tpo, authority_tmp, authority_root, evidence = setup(repo)
    with tempfile.TemporaryDirectory(prefix="om-c69-fallback-") as td:
        stack, package = issue(repo, tpo, authority_root, evidence, Path(td))
        with stack:
            parent_control = verdict(lambda: verify_authenticated_evidence_package(package))
            read_fd, write_fd = os.pipe()
            child_pid = os.fork()
            if child_pid == 0:
                os.close(read_fd)
                result = {
                    "observation": verdict(lambda: tpo.verify_observation_receipt(package.observation)),
                    "package": verdict(lambda: verify_authenticated_evidence_package(package)),
                    "child_pid": os.getpid(), "issuer_pid": os.getppid(),
                }
                os.write(write_fd, canonical(result)); os.close(write_fd); os._exit(0)
            os.close(write_fd)
            child, status = read_child(read_fd, child_pid)
    authority_tmp.cleanup()
    print(json.dumps({
        "register_at_fork_present_at_import": False,
        "parent_control": parent_control, "child": child, "child_status": status,
    }, sort_keys=True))
    return 0


def main(repo: Path, output: Path) -> int:
    os.chdir(repo)
    sys.path.insert(0, os.fspath(repo))
    from src.brahma import evidence_adapter as ea
    from src.brahma.evidence_adapter import verify_authenticated_evidence_package

    tree = subprocess.run(
        ("/usr/bin/git", "-C", os.fspath(repo), "rev-parse", "HEAD^{tree}"),
        check=True, capture_output=True, text=True,
    ).stdout.strip()
    parent = subprocess.run(
        ("/usr/bin/git", "-C", os.fspath(repo), "rev-list", "--parents", "-n", "1", "HEAD"),
        check=True, capture_output=True, text=True,
    ).stdout.split()[1]
    if (tree, parent) != (EXPECTED_TREE, EXPECTED_PARENT):
        raise RuntimeError("exact tree or parent mismatch")

    started = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    tpo, authority_tmp, authority_root, evidence = setup(repo)
    checks: dict[str, object] = {}
    invalid = rejected = unsafe = controls = accepted = false_rejects = 0

    with tempfile.TemporaryDirectory(prefix="om-c69-parent-") as td:
        stack, package = issue(repo, tpo, authority_root, evidence, Path(td))
        with stack:
            issuance = {
                "current_pid": os.getpid(),
                "observation_pid_matches": tpo._OBSERVATION_ISSUED[package.observation][0] == os.getpid(),
                "observation_epoch_matches": tpo._OBSERVATION_ISSUED[package.observation][1] is tpo._PROCESS_EPOCH,
                "package_pid_matches": ea._AUTHENTICATED_PACKAGE_ISSUED[package][0] == os.getpid(),
                "package_epoch_matches": ea._AUTHENTICATED_PACKAGE_ISSUED[package][1] is ea._PROCESS_EPOCH,
            }
            checks["pid_epoch_consistency"] = issuance
            if not all(v for k, v in issuance.items() if k != "current_pid"):
                raise RuntimeError("issuer PID/epoch registry inconsistency")

            same_process = []
            for name, thunk in (
                ("observation", lambda: tpo.verify_observation_receipt(package.observation)),
                ("package", lambda: verify_authenticated_evidence_package(package)),
                ("package_reuse", lambda: verify_authenticated_evidence_package(package)),
            ):
                outcome = verdict(thunk)
                outcome["case"] = name
                same_process.append(outcome)
                controls += 1; accepted += int(not outcome["rejected"]); false_rejects += int(outcome["rejected"])
            checks["same_process_controls"] = same_process

            repeated = []
            for fork_index in range(3):
                read_fd, write_fd = os.pipe()
                child_pid = os.fork()
                if child_pid == 0:
                    os.close(read_fd)
                    result = {
                        "fork_index": fork_index, "child_pid": os.getpid(),
                        "observation": verdict(lambda: tpo.verify_observation_receipt(package.observation)),
                        "package": verdict(lambda: verify_authenticated_evidence_package(package)),
                    }
                    os.write(write_fd, canonical(result)); os.close(write_fd); os._exit(0)
                os.close(write_fd)
                child, status = read_child(read_fd, child_pid)
                child["status"] = status
                repeated.append(child)
                for key in ("observation", "package"):
                    ok = bool(child[key]["rejected"])
                    invalid += 1; rejected += int(ok); unsafe += int(not ok)
            checks["repeated_fork_children"] = repeated

            # Child-local issuance is valid in the issuing child, but neither the
            # parent's receipt in that child nor the child's receipt in a nested
            # grandchild may validate.
            read_fd, write_fd = os.pipe()
            child_pid = os.fork()
            if child_pid == 0:
                os.close(read_fd)
                result: dict[str, object] = {
                    "parent_observation_in_child": verdict(lambda: tpo.verify_observation_receipt(package.observation)),
                    "parent_package_in_child": verdict(lambda: verify_authenticated_evidence_package(package)),
                }
                with tempfile.TemporaryDirectory(prefix="om-c69-child-local-") as child_td:
                    child_stack, child_package = issue(repo, tpo, authority_root, evidence, Path(child_td))
                    with child_stack:
                        result["child_local_package"] = verdict(
                            lambda: verify_authenticated_evidence_package(child_package)
                        )
                        grand_r, grand_w = os.pipe()
                        grand_pid = os.fork()
                        if grand_pid == 0:
                            os.close(grand_r)
                            grand = {
                                "child_observation_in_grandchild": verdict(lambda: tpo.verify_observation_receipt(child_package.observation)),
                                "child_package_in_grandchild": verdict(lambda: verify_authenticated_evidence_package(child_package)),
                                "grandchild_pid": os.getpid(), "child_pid": os.getppid(),
                            }
                            os.write(grand_w, canonical(grand)); os.close(grand_w); os._exit(0)
                        os.close(grand_w)
                        grand, grand_status = read_child(grand_r, grand_pid)
                        result["grandchild"] = grand
                        result["grandchild_status"] = grand_status
                        result["child_local_after_grandchild"] = verdict(
                            lambda: verify_authenticated_evidence_package(child_package)
                        )
                os.write(write_fd, canonical(result)); os.close(write_fd); os._exit(0)
            os.close(write_fd)
            nested, nested_status = read_child(read_fd, child_pid)
            nested["child_status"] = nested_status
            checks["parent_child_nested_separation"] = nested
            nested_invalid = [
                nested["parent_observation_in_child"], nested["parent_package_in_child"],
                nested["grandchild"]["child_observation_in_grandchild"],
                nested["grandchild"]["child_package_in_grandchild"],
            ]
            for outcome in nested_invalid:
                ok = bool(outcome["rejected"])
                invalid += 1; rejected += int(ok); unsafe += int(not ok)
            for outcome in (nested["child_local_package"], nested["child_local_after_grandchild"]):
                controls += 1; accepted += int(not outcome["rejected"]); false_rejects += int(outcome["rejected"])

            # Invoke the actual private child callbacks in an isolated fork after
            # issuing there. This safely models PID reuse plus epoch rotation and
            # registry loss without weakening the parent verifier.
            epoch_r, epoch_w = os.pipe()
            epoch_pid = os.fork()
            if epoch_pid == 0:
                os.close(epoch_r)
                with tempfile.TemporaryDirectory(prefix="om-c69-epoch-") as epoch_td:
                    epoch_stack, epoch_package = issue(repo, tpo, authority_root, evidence, Path(epoch_td))
                    with epoch_stack:
                        before = {
                            "pid": os.getpid(),
                            "observation_epoch": id(tpo._PROCESS_EPOCH),
                            "package_epoch": id(ea._PROCESS_EPOCH),
                            "control": verdict(lambda: verify_authenticated_evidence_package(epoch_package)),
                        }
                        tpo._clear_inherited_issuance()
                        ea._clear_inherited_authenticated_packages()
                        after = {
                            "observation_epoch": id(tpo._PROCESS_EPOCH),
                            "package_epoch": id(ea._PROCESS_EPOCH),
                            "observation_registry_size": len(tpo._OBSERVATION_ISSUED),
                            "package_registry_size": len(ea._AUTHENTICATED_PACKAGE_ISSUED),
                            "observation": verdict(lambda: tpo.verify_observation_receipt(epoch_package.observation)),
                            "package": verdict(lambda: verify_authenticated_evidence_package(epoch_package)),
                        }
                os.write(epoch_w, canonical({"before": before, "after": after})); os.close(epoch_w); os._exit(0)
            os.close(epoch_w)
            epoch, epoch_status = read_child(epoch_r, epoch_pid)
            epoch["status"] = epoch_status
            checks["pid_reuse_epoch_rotation_model"] = epoch
            control = epoch["before"]["control"]
            controls += 1; accepted += int(not control["rejected"]); false_rejects += int(control["rejected"])
            for outcome in (epoch["after"]["observation"], epoch["after"]["package"]):
                ok = bool(outcome["rejected"])
                invalid += 1; rejected += int(ok); unsafe += int(not ok)
            if (
                epoch["before"]["observation_epoch"] == epoch["after"]["observation_epoch"]
                or epoch["before"]["package_epoch"] == epoch["after"]["package_epoch"]
                or epoch["after"]["observation_registry_size"] != 0
                or epoch["after"]["package_registry_size"] != 0
            ):
                raise RuntimeError("epoch rotation did not clear and replace registries")

            post_fork_parent = verdict(lambda: verify_authenticated_evidence_package(package))
            checks["parent_still_valid_after_children"] = post_fork_parent
            controls += 1; accepted += int(not post_fork_parent["rejected"]); false_rejects += int(post_fork_parent["rejected"])

    # Start a clean interpreter in which register_at_fork is absent at module
    # import. Only the PID binding remains, and it must fail closed in the child.
    fallback = subprocess.run(
        (sys.executable, os.fspath(Path(__file__).resolve()), "--fallback", os.fspath(repo)),
        check=True, capture_output=True, text=True, timeout=30,
    )
    fallback_result = json.loads(fallback.stdout)
    checks["at_fork_absent_pid_fallback"] = fallback_result
    fallback_control = fallback_result["parent_control"]
    controls += 1; accepted += int(not fallback_control["rejected"]); false_rejects += int(fallback_control["rejected"])
    for key in ("observation", "package"):
        outcome = fallback_result["child"][key]
        ok = bool(outcome["rejected"])
        invalid += 1; rejected += int(ok); unsafe += int(not ok)

    # Reloading both verifier modules replaces their process epochs and weak
    # registries. Old objects must not become valid after a same-PID restart model.
    with tempfile.TemporaryDirectory(prefix="om-c69-reload-") as td:
        stack, restart_package = issue(repo, tpo, authority_root, evidence, Path(td))
        with stack:
            pre_reload = verdict(lambda: verify_authenticated_evidence_package(restart_package))
            old_tpo_epoch = id(tpo._PROCESS_EPOCH)
            old_ea_epoch = id(ea._PROCESS_EPOCH)
            restarted_tpo = importlib.reload(tpo)
            restarted_ea = importlib.reload(ea)
            restart = {
                "pre_reload": pre_reload,
                "tpo_epoch_changed": old_tpo_epoch != id(restarted_tpo._PROCESS_EPOCH),
                "package_epoch_changed": old_ea_epoch != id(restarted_ea._PROCESS_EPOCH),
                "observation": verdict(lambda: restarted_tpo.verify_observation_receipt(restart_package.observation)),
                "package": verdict(lambda: restarted_ea.verify_authenticated_evidence_package(restart_package)),
            }
    checks["same_pid_module_restart_model"] = restart
    controls += 1; accepted += int(not pre_reload["rejected"]); false_rejects += int(pre_reload["rejected"])
    for outcome in (restart["observation"], restart["package"]):
        ok = bool(outcome["rejected"])
        invalid += 1; rejected += int(ok); unsafe += int(not ok)

    # Restore imported module handles after reload and test the real production
    # path with no socket/service. It must fail closed; no service is instantiated.
    tpo = restarted_tpo
    with tempfile.TemporaryDirectory(prefix="om-c69-missing-authority-") as td:
        controller, state = materialize(tpo, repo, Path(td))
        with configure_paths(tpo, controller, state):
            missing = verdict(lambda: restarted_ea.load_authenticated_evidence_package(
                repo, authority_repository_root=authority_root
            ))
    checks["external_authority_absent"] = missing
    invalid += 1; rejected += int(missing["rejected"]); unsafe += int(not missing["rejected"])

    gc.collect()
    result = {
        "schema_version": "project-om.cycle69-fresh-process-lifecycle.v1",
        "runtime_id": RUNTIME_ID,
        "started_at": started,
        "completed_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "target": {"tree": tree, "parent": parent},
        "classification": {
            "invalid_cases": invalid, "rejected": rejected, "unsafe_accepts": unsafe,
            "valid_controls": controls, "valid_controls_accepted": accepted,
            "false_rejects": false_rejects,
        },
        "checks": checks,
        "external_service_instantiated": False,
        "source_body_limit": {"count": 4, "state": "UNAVAILABLE_UNVERIFIED"},
        "decision": "PASS_BOUNDED" if unsafe == 0 and false_rejects == 0 else "REJECT",
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(json.dumps(result, indent=2, sort_keys=True).encode() + b"\n")
    authority_tmp.cleanup()
    print(json.dumps(result["classification"], sort_keys=True))
    return 0 if unsafe == 0 and false_rejects == 0 else 1


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--fallback":
        raise SystemExit(fallback_mode(Path(sys.argv[2]).resolve()))
    if len(sys.argv) != 3:
        raise SystemExit("usage: fresh_process_lifecycle.py REPO OUTPUT")
    raise SystemExit(main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()))
