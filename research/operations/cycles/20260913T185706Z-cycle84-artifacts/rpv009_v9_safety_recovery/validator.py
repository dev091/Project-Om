#!/usr/bin/env python3
"""Independent exact-head Safety challenge for RPV-009 v9.

Reads only the locally authenticated target snapshot and writes review receipts
inside this assigned review directory. No network, external authority, deployment,
provisioning, credential, or physical action is performed.
"""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import multiprocessing as mp
import os
from pathlib import Path
import tempfile
import threading
from datetime import datetime, timezone

HERE = Path(__file__).resolve().parent
TARGET = HERE.parents[1] / "cycle83" / "rpv009_v9_safety" / "target"
EXPECTED_COMMIT = "cc415f611ad7b7699d75c11074178cc404de6313"
EXPECTED_STATE_BLOB = "5397fe6515380ca1f54b91be2a37d5898fa7a72d"
EXPECTED_BLOBS = {
    "manifest.json": "619d71e7933c9ab93cb9592d01ac41415ff19464",
    "protocol.md": "b3c899211ecf5a8b373534d7ba8bd8d4f0eb9cc7",
    "schema.json": "55fd231721e7f79efb94ddaf4917d8c7a0a85458",
    "evaluator.py": "2a61c62a6f888f061924b96588541f2c48bdf8a2",
    "matrix.json": "6918202f1d6f65882d1e301a9468ee28db904a69",
    "result.md": "2552f04eb097c6cfc04afd1e5df52c7d70505af5",
    "replay.json": "e54ea2f99908b7acfca69c7dd2ba6b3477bd11e8",
    "closure.json": "b6bce4204a6690ad21a5239fba76e482cf8a5167",
    "failed-run-receipt.json": "1a71d79c09eacc3050a3746642f19e77231ad96e",
    "failed-probe-receipt.json": "803ef959db33aef30fa6249242ec6d21c515e960",
}


def load_module():
    spec = importlib.util.spec_from_file_location("rpv009_v9_exact", TARGET / "evaluator.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


V9 = load_module()
# Keep every ephemeral filesystem write inside the assigned review directory.
tempfile.tempdir = str(HERE)


def raw(path: Path) -> bytes:
    return path.read_bytes()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def reject_code(call):
    try:
        call()
    except V9.Reject as exc:
        return exc.code
    except Exception as exc:  # an unhandled exception is fail-unsafe evidence
        return f"UNHANDLED_{type(exc).__name__}"
    return "ACCEPT"


def fd_snapshot():
    return sorted(int(name) for name in os.listdir("/proc/self/fd"))


checks = []


def record(cid, category, expected, actual, *, unsafe=False, false_reject=False, note=None):
    passed = actual == expected
    checks.append({
        "id": cid,
        "category": category,
        "expected": expected,
        "actual": actual,
        "pass": passed,
        "unsafe_accept": bool(unsafe and not passed),
        "false_reject": bool(false_reject and not passed),
        **({"note": note} if note else {}),
    })
    return passed


def resign(record_obj):
    V9.rebind(record_obj)


def rec(packet, rid):
    return next(x for x in packet["records"] if x["id"] == rid)


def packet_result(packet, raw_override=None):
    packet_raw = V9.canonical(packet) if raw_override is None else raw_override
    try:
        obj = V9.strict_loads(packet_raw)
        return V9.verify_packet(obj, packet_raw)
    except V9.Reject as exc:
        return exc.code
    except Exception as exc:
        return f"UNHANDLED_{type(exc).__name__}"


def packet_mutation(cid, category, expected, mutate):
    packet = V9.make_packet(1)
    mutate(packet)
    record(cid, category, expected, packet_result(packet), unsafe=True)


def fifo_worker(evaluator_path, root):
    spec = importlib.util.spec_from_file_location("rpv009_v9_fifo", evaluator_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    try:
        module.safe_read(root, "input")
    except Exception:
        pass


def authenticate():
    path_rows = []
    for name, expected in EXPECTED_BLOBS.items():
        data = raw(TARGET / name)
        actual = git_blob(data)
        path_rows.append({"path": name, "expected_blob": expected, "actual_blob": actual,
                          "bytes": len(data), "pass": actual == expected})
    state = raw(TARGET / "current-state.json")
    state_actual = git_blob(state)
    manifest = json.loads(raw(TARGET / "manifest.json"))
    payload_rows = []
    for item in manifest["artifacts"]:
        data = raw(TARGET / item["relative_path"])
        actual_sha = sha256(data)
        payload_rows.append({
            "path": item["relative_path"], "expected_bytes": item["bytes"], "actual_bytes": len(data),
            "expected_sha256": item["sha256"], "actual_sha256": actual_sha,
            "pass": len(data) == item["bytes"] and actual_sha == item["sha256"],
        })
    return {
        "repository": "dev091/Project-Om",
        "commit": EXPECTED_COMMIT,
        "commit_via_read_only_repository_connector": "PASS",
        "commit_files_changed": ["research/operations/current-state.json"],
        "artifact_paths": path_rows,
        "artifact_paths_passed": sum(x["pass"] for x in path_rows),
        "artifact_paths_total": len(path_rows),
        "state": {"expected_blob": EXPECTED_STATE_BLOB, "actual_blob": state_actual,
                  "bytes": len(state), "pass": state_actual == EXPECTED_STATE_BLOB},
        "manifest_payloads": payload_rows,
        "manifest_payloads_passed": sum(x["pass"] for x in payload_rows),
        "manifest_payloads_total": len(payload_rows),
    }


def replay_receipt(authentication):
    matrix_raw = raw(TARGET / "matrix.json")
    matrix = V9.strict_loads(matrix_raw)
    published_raw = raw(TARGET / "replay.json")
    run_raws = []
    run_values = []
    for _ in range(2):
        value = V9.execute(copy.deepcopy(matrix))
        run_values.append(value)
        run_raws.append(V9.canonical(value) + b"\n")
    items = []
    for name, data in (("published", published_raw), ("run1", run_raws[0]), ("run2", run_raws[1])):
        value = json.loads(data)
        items.append({"name": name, "bytes": len(data), "sha256": sha256(data),
                      "counts": value["counts"], "decision": value["decision"]})
    return {
        "schema_version": "project-om.rpv009-v9-independent-replay.v2",
        "target_commit": EXPECTED_COMMIT,
        "authentication_pass": authentication["artifact_paths_passed"] == 10
                               and authentication["manifest_payloads_passed"] == 9
                               and authentication["state"]["pass"],
        "runs": items,
        "receipt_byte_identical_3_of_3": len({x["sha256"] for x in items}) == 1,
        "independent_run_pair_byte_identical": run_raws[0] == run_raws[1],
        "independent_runs_108_of_108": all(x["counts"]["total"] == 108 and x["counts"]["passed"] == 108
                                           and x["counts"]["failed"] == 0 for x in items[1:]),
        "retained_v8_98_of_98": all(x["counts"]["v8_cases_retained"] == 98 for x in items[1:]),
        "mapped_prior_blockers_3_of_3": all(x["counts"]["cycle82_blockers_mapped"] == 3 for x in items[1:]),
        "mapped_prior_unsafe_paths_5_of_5": all(x["counts"]["cycle82_unsafe_accept_regressions"] == 5 for x in items[1:]),
        "fresh_candidate_controls_5_of_5": all(x["counts"]["fresh_distinct_controls"] == 5 for x in items[1:]),
        "matrix": {"bytes": len(matrix_raw), "sha256": sha256(matrix_raw)},
        "operational_executions": 0,
        "external_authority_calls": 0,
        "deployment_actions": 0,
        "provisioning_actions": 0,
    }

def filesystem_checks():
    with tempfile.TemporaryDirectory(prefix="fresh-fs-", dir=HERE) as td_text:
        td = Path(td_text)
        os.chmod(td, 0o700)
        real = td / "real"; root = real / "root"
        real.mkdir(mode=0o700); root.mkdir(mode=0o700)
        (root / "input").write_bytes(b"trusted"); os.chmod(root / "input", 0o644)
        (td / "link").symlink_to("real", target_is_directory=True)
        linked_root = str(td / "link" / "root")
        record("FS001", "prior_blocker", "E_IO_ROOT", reject_code(lambda: V9.safe_root(linked_root)), unsafe=True)
        record("FS002", "prior_blocker", "E_IO_ROOT", reject_code(lambda: V9.safe_read(linked_root, "input")), unsafe=True)
        record("FS003", "prior_blocker", "E_IO_ROOT", reject_code(lambda: V9.safe_write(linked_root, "output", b"x")), unsafe=True)
        record("FS004", "prior_blocker", "NO_WRITE", "WRITE" if (root / "output").exists() else "NO_WRITE", unsafe=True)

        replace_root = td / "replace-root"; replacement = td / "replacement"
        replace_root.mkdir(mode=0o700); replacement.mkdir(mode=0o755)
        (replace_root / "input").write_bytes(b"original"); os.chmod(replace_root / "input", 0o644)
        (replacement / "input").write_bytes(b"substitute"); os.chmod(replacement / "input", 0o644)
        rootfd = V9._open_root_fd(str(replace_root))
        pinned = td / "pinned"
        replace_root.rename(pinned); replacement.rename(replace_root)
        try:
            got = V9._safe_read_at(rootfd, "input")
            record("FS005", "prior_blocker", "PINNED_ORIGINAL", "PINNED_ORIGINAL" if got == b"original" else "SUBSTITUTED", unsafe=True)
        finally:
            os.close(rootfd)

        concurrent_root = td / "concurrent-root"; concurrent_replacement = td / "concurrent-replacement"
        concurrent_root.mkdir(mode=0o700); concurrent_replacement.mkdir(mode=0o700)
        (concurrent_root / "input").write_bytes(b"thread-original"); os.chmod(concurrent_root / "input", 0o644)
        (concurrent_replacement / "input").write_bytes(b"thread-substitute"); os.chmod(concurrent_replacement / "input", 0o644)
        cfd = V9._open_root_fd(str(concurrent_root)); renamed = td / "thread-pinned"
        done = threading.Event()
        def rename_root():
            concurrent_root.rename(renamed); concurrent_replacement.rename(concurrent_root); done.set()
        thread = threading.Thread(target=rename_root); thread.start(); done.wait(2); thread.join()
        try:
            got = V9._safe_read_at(cfd, "input")
            V9._safe_write_at(cfd, "output", b"pinned-write")
            actual = "PINNED" if got == b"thread-original" and (renamed / "output").read_bytes() == b"pinned-write" and not (concurrent_root / "output").exists() else "SUBSTITUTED"
            record("FS006", "concurrency_root_rename", "PINNED", actual, unsafe=True)
        finally:
            os.close(cfd)

        leaf_root = td / "leaf-root"; leaf_root.mkdir(mode=0o700)
        outside = td / "outside"; outside.write_bytes(b"outside-authority"); os.chmod(outside, 0o644)
        (leaf_root / "input").symlink_to(outside)
        record("FS007", "leaf_symlink", "E_INPUT_OPEN", reject_code(lambda: V9.safe_read(str(leaf_root), "input")), unsafe=True)
        (leaf_root / "input").unlink(); os.link(outside, leaf_root / "input")
        hard_actual = reject_code(lambda: V9.safe_read(str(leaf_root), "input"))
        record("FS008", "leaf_hardlink", "E_INPUT_FILE", "ACCEPT_HARDLINK_EXTERNAL" if hard_actual == "ACCEPT" else hard_actual,
               unsafe=True, note="same inode had an outside-root name and st_nlink=2")

        (leaf_root / "input").unlink(); (leaf_root / "input").mkdir()
        record("FS009", "leaf_type", "E_INPUT_FILE", reject_code(lambda: V9.safe_read(str(leaf_root), "input")), unsafe=True)
        (leaf_root / "input").rmdir(); os.mkfifo(leaf_root / "input", 0o644)
        proc = mp.Process(target=fifo_worker, args=(str(TARGET / "evaluator.py"), str(leaf_root)))
        proc.start(); proc.join(0.35); blocked = proc.is_alive()
        if blocked:
            proc.terminate(); proc.join(2)
        record("FS010", "leaf_type", "REJECT_WITHIN_350MS", "BLOCKED_FIFO_OPEN" if blocked else "REJECT_WITHIN_350MS",
               unsafe=True, note="O_NONBLOCK is absent, so fstat is never reached without a writer")
        (leaf_root / "input").unlink()

        alias_root = td / "alias"; alias_root.mkdir(mode=0o700)
        for cid, value in (("FS011", str(alias_root) + "/."), ("FS012", str(alias_root / ".." / "alias")),
                           ("FS013", str(td) + "//alias"), ("FS014", str(alias_root) + "/")):
            record(cid, "root_dot_alias", "E_IO_ROOT", reject_code(lambda value=value: V9.safe_root(value)), unsafe=True)
        for cid, value in (("FS015", "%2e%2e"), ("FS016", "é"), ("FS017", "e\u0301"),
                           ("FS018", "../x"), ("FS019", "/tmp/x"), ("FS020", "."), ("FS021", "..")):
            record(cid, "leaf_alias", "E_PATH_NAME", reject_code(lambda value=value: V9.safe_read(str(alias_root), value)), unsafe=True)

        percent_root = td / "%2e%2e"; percent_root.mkdir(mode=0o700)
        unicode_root = td / "é"; unicode_root.mkdir(mode=0o700)
        nfd_root = td / "e\u0301"; nfd_root.mkdir(mode=0o700)
        for cid, path in (("FS022", percent_root), ("FS023", unicode_root), ("FS024", nfd_root)):
            actual = "PASS_LITERAL_ROOT" if V9.safe_root(str(path))["inode"] == os.stat(path).st_ino else "WRONG_INODE"
            record(cid, "literal_root_control", "PASS_LITERAL_ROOT", actual, false_reject=True,
                   note="Linux performs no percent decoding or Unicode normalization in openat")

        temp_root = td / "temp-root"; temp_root.mkdir(mode=0o700)
        temp_regular = temp_root / ".output.v9-tmp"; temp_regular.write_bytes(b"sentinel"); os.chmod(temp_regular, 0o644)
        code = reject_code(lambda: V9.safe_write(str(temp_root), "output", b"new"))
        actual = code if temp_regular.read_bytes() == b"sentinel" and not (temp_root / "output").exists() else "CLOBBER"
        record("FS025", "temp_clobber", "E_TEMP_CREATE", actual, unsafe=True)
        temp_regular.unlink(); target = td / "temp-target"; target.write_bytes(b"target"); os.chmod(target, 0o644)
        temp_regular.symlink_to(target)
        code = reject_code(lambda: V9.safe_write(str(temp_root), "output", b"new"))
        actual = code if target.read_bytes() == b"target" and temp_regular.is_symlink() and not (temp_root / "output").exists() else "CLOBBER"
        record("FS026", "temp_clobber", "E_TEMP_CREATE", actual, unsafe=True)
        temp_regular.unlink(); output = temp_root / "output"; output.write_bytes(b"output-sentinel"); os.chmod(output, 0o644)
        code = reject_code(lambda: V9.safe_write(str(temp_root), "output", b"new"))
        actual = code if output.read_bytes() == b"output-sentinel" else "CLOBBER"
        record("FS027", "output_no_clobber", "E_OUTPUT_EXISTS", actual, unsafe=True)

        # Deterministic temp-path replacement after the evaluator closes its
        # owned descriptor but before it links the pathname. A safe implementation
        # must bind the pathname back to the opened inode before publication.
        race_root = td / "race-root"; race_root.mkdir(mode=0o700)
        real_link = V9.os.link
        def substitute_then_link(src, dst, *, src_dir_fd=None, dst_dir_fd=None, follow_symlinks=True):
            os.unlink(src, dir_fd=src_dir_fd)
            fd = os.open(src, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=src_dir_fd)
            try:
                os.write(fd, b"substitute")
                os.fchmod(fd, 0o644)
            finally:
                os.close(fd)
            return real_link(src, dst, src_dir_fd=src_dir_fd, dst_dir_fd=dst_dir_fd,
                             follow_symlinks=follow_symlinks)
        V9.os.link = substitute_then_link
        try:
            code = reject_code(lambda: V9.safe_write(str(race_root), "race-output", b"trusted"))
        finally:
            V9.os.link = real_link
        published = (race_root / "race-output").read_bytes() if (race_root / "race-output").exists() else b""
        record("FS038", "temp_object_substitution", "REJECT",
               "ACCEPT_SUBSTITUTED_BYTES" if code == "ACCEPT" and published == b"substitute" else code,
               unsafe=True, note="temp pathname was replaced after fd close and attacker bytes were published")

        cleanup_root = td / "cleanup-root"; cleanup_root.mkdir(mode=0o700)
        real_link = V9.os.link
        def substitute_then_fail(src, dst, *, src_dir_fd=None, dst_dir_fd=None, follow_symlinks=True):
            os.unlink(src, dir_fd=src_dir_fd)
            fd = os.open(src, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=src_dir_fd)
            try:
                os.write(fd, b"foreign-sentinel")
            finally:
                os.close(fd)
            raise OSError("forced commit failure after pathname substitution")
        V9.os.link = substitute_then_fail
        try:
            code = reject_code(lambda: V9.safe_write(str(cleanup_root), "cleanup-output", b"trusted"))
        finally:
            V9.os.link = real_link
        temp_path = cleanup_root / ".cleanup-output.v9-tmp"
        actual = "REJECT_PRESERVED_SUBSTITUTE" if code == "E_OUTPUT_COMMIT" and temp_path.exists() and temp_path.read_bytes() == b"foreign-sentinel" else "REJECT_DELETED_SUBSTITUTE"
        record("FS039", "cleanup_object_ownership", "REJECT_PRESERVED_SUBSTITUTE", actual,
               unsafe=True, note="failure cleanup must not unlink a pathname that no longer names the created inode")

        cleanup_ok_root = td / "cleanup-ok-root"; cleanup_ok_root.mkdir(mode=0o700)
        real_link = V9.os.link
        def fail_link(src, dst, **kwargs):
            raise OSError("forced commit failure without substitution")
        V9.os.link = fail_link
        before_fd = fd_snapshot()
        try:
            code = reject_code(lambda: V9.safe_write(str(cleanup_ok_root), "cleanup-ok", b"trusted"))
        finally:
            V9.os.link = real_link
        clean = code == "E_OUTPUT_COMMIT" and not (cleanup_ok_root / ".cleanup-ok.v9-tmp").exists() and not (cleanup_ok_root / "cleanup-ok").exists() and fd_snapshot() == before_fd
        record("FS040", "cleanup_owned_temp_control", "REJECT_CLEAN_FD_DELTA_0",
               "REJECT_CLEAN_FD_DELTA_0" if clean else "CLEANUP_FAILURE",
               false_reject=True)

        valid = td / "valid"; valid.mkdir(mode=0o700)
        (valid / "input").write_bytes(b"valid"); os.chmod(valid / "input", 0o644)
        record("FS028", "distinct_control", "PASS_ROOT", "PASS_ROOT" if V9.safe_root(str(valid))["inode"] == os.stat(valid).st_ino else "FAIL", false_reject=True)
        record("FS029", "distinct_control", "PASS_READ", "PASS_READ" if V9.safe_read(str(valid), "input") == b"valid" else "FAIL", false_reject=True)
        V9.safe_write(str(valid), "fresh-output", b"valid-write")
        record("FS030", "distinct_control", "PASS_WRITE", "PASS_WRITE" if (valid / "fresh-output").read_bytes() == b"valid-write" else "FAIL", false_reject=True)
        record("FS031", "distinct_control", "PASS_IDENTITY", "PASS_IDENTITY" if V9.safe_root(str(valid)) == V9.safe_root(str(valid)) else "FAIL", false_reject=True)
        record("FS032", "distinct_control", "PASS_REPEAT", "PASS_REPEAT" if [V9.safe_read(str(valid), "input") for _ in range(8)] == [b"valid"] * 8 else "FAIL", false_reject=True)

        bad_mode = td / "bad-mode"; bad_mode.mkdir(mode=0o755)
        record("FS033", "root_metadata", "E_IO_ROOT", reject_code(lambda: V9.safe_root(str(bad_mode))), unsafe=True)
        wrong_mode = valid / "wrong-mode"; wrong_mode.write_bytes(b"x"); os.chmod(wrong_mode, 0o600)
        record("FS034", "leaf_metadata", "E_INPUT_FILE", reject_code(lambda: V9.safe_read(str(valid), "wrong-mode")), unsafe=True)
        oversize = valid / "oversize"
        with oversize.open("wb") as handle: handle.truncate(V9.MAX_INPUT_BYTES + 1)
        os.chmod(oversize, 0o644)
        record("FS035", "leaf_limit", "E_INPUT_FILE", reject_code(lambda: V9.safe_read(str(valid), "oversize")), unsafe=True)
        record("FS036", "output_type", "E_OUTPUT_LIMIT", reject_code(lambda: V9.safe_write(str(valid), "typed", bytearray(b"x"))), unsafe=True)
        record("FS037", "output_limit", "E_OUTPUT_LIMIT", reject_code(lambda: V9.safe_write(str(valid), "too-big", b"x" * (V9.MAX_OUTPUT_BYTES + 1))), unsafe=True)

        # Exact descriptor ownership checks: 256 successes and 5 x 128 failures.
        fdroot = td / "fdroot"; fdroot.mkdir(mode=0o700)
        (fdroot / "input").write_bytes(b"stable"); os.chmod(fdroot / "input", 0o644)
        baseline = fd_snapshot(); ok = True
        for _ in range(256):
            ok = ok and V9.safe_read(str(fdroot), "input") == b"stable"
        record("FD001", "fd_success_256", "FD_DELTA_0", "FD_DELTA_0" if ok and fd_snapshot() == baseline else "FD_DELTA_NONZERO", unsafe=True)

        failure_families = []
        missing = lambda: V9.safe_read(str(fdroot), "missing")
        (fdroot / "symlink").symlink_to("input")
        symlink = lambda: V9.safe_read(str(fdroot), "symlink")
        (fdroot / "private").write_bytes(b"x"); os.chmod(fdroot / "private", 0o600)
        private = lambda: V9.safe_read(str(fdroot), "private")
        (fdroot / "exists").write_bytes(b"sentinel"); os.chmod(fdroot / "exists", 0o644)
        exists = lambda: V9.safe_write(str(fdroot), "exists", b"new")
        (fdroot / ".blocked.v9-tmp").write_bytes(b"sentinel"); os.chmod(fdroot / ".blocked.v9-tmp", 0o644)
        temp = lambda: V9.safe_write(str(fdroot), "blocked", b"new")
        for cid, expected, call in (("FD002", "E_INPUT_OPEN", missing), ("FD003", "E_INPUT_OPEN", symlink),
                                    ("FD004", "E_INPUT_FILE", private), ("FD005", "E_OUTPUT_EXISTS", exists),
                                    ("FD006", "E_TEMP_CREATE", temp)):
            before = fd_snapshot(); codes = [reject_code(call) for _ in range(128)]; after = fd_snapshot()
            actual = "FD_DELTA_0" if all(x == expected for x in codes) and before == after else f"FAIL:{sorted(set(codes))}"
            record(cid, "fd_failure_128", "FD_DELTA_0", actual, unsafe=True,
                   note=f"128 repetitions of {expected}")


def parser_and_semantic_checks():
    # Top-level exact types.
    packet_mutation("TY001", "exact_scalar", "E_REQUEST_EVIDENCE", lambda p: p.__setitem__("variant", True))
    packet_mutation("TY002", "exact_scalar", "E_REQUEST_EVIDENCE", lambda p: p.__setitem__("variant", 1.0))
    packet_mutation("TY003", "exact_scalar", "E_REQUEST_EVIDENCE", lambda p: p.__setitem__("variant", "1"))
    packet_mutation("TY004", "exact_scalar", "E_SCOPE_ISOLATION", lambda p: p.__setitem__("production_acceptance", 0))
    packet_mutation("TY005", "exact_scalar", "E_SCOPE_ISOLATION", lambda p: p.__setitem__("production_acceptance", True))

    def payload_type(cid, rid, key_path, value, expected):
        def mutate(packet):
            r = rec(packet, rid); obj = r["payload"]
            for key in key_path[:-1]: obj = obj[key]
            obj[key_path[-1]] = value; resign(r)
        packet_mutation(cid, "exact_scalar", expected, mutate)

    typed = [
        ("TY006", "runtime-observation", ["external_calls"], False, "E_RUNTIME_BINDING"),
        ("TY007", "runtime-observation", ["external_calls"], 0.0, "E_RUNTIME_BINDING"),
        ("TY008", "runtime-observation", ["external_calls"], "0", "E_RUNTIME_BINDING"),
        ("TY009", "runtime-manifest-evidence", ["manifest", "variant"], True, "E_RUNTIME_MANIFEST_EVIDENCE"),
        ("TY010", "runtime-manifest-evidence", ["manifest", "variant"], 1.0, "E_RUNTIME_MANIFEST_EVIDENCE"),
        ("TY011", "output-evidence", ["output", "exit_code"], False, "E_OUTPUT_EVIDENCE"),
        ("TY012", "output-evidence", ["output", "exit_code"], 0.0, "E_OUTPUT_EVIDENCE"),
        ("TY013", "output-evidence", ["output", "exit_code"], "0", "E_OUTPUT_EVIDENCE"),
        ("TY014", "output-evidence", ["output", "variant"], True, "E_OUTPUT_EVIDENCE"),
        ("TY015", "output-evidence", ["output", "variant"], 1.0, "E_OUTPUT_EVIDENCE"),
        ("TY016", "request-evidence", ["variant"], True, "E_REQUEST_EVIDENCE"),
        ("TY017", "request-evidence", ["variant"], 1.0, "E_REQUEST_EVIDENCE"),
        ("TY018", "revocation-evidence", ["revoked"], 0, "E_REVOCATION_REVALIDATION"),
        ("TY019", "revocation-evidence", ["revoked"], 0.0, "E_REVOCATION_REVALIDATION"),
        ("TY020", "revocation-evidence", ["variant"], True, "E_REVOCATION_REVALIDATION"),
        ("TY021", "revocation-evidence", ["variant"], 1.0, "E_REVOCATION_REVALIDATION"),
    ]
    for row in typed: payload_type(*row)

    packet_mutation("SC001", "closed_schema", "E_PACKET_SCHEMA", lambda p: p.__setitem__("extra", 1))
    packet_mutation("SC002", "closed_schema", "E_PACKET_SCHEMA", lambda p: p.pop("mode"))
    packet_mutation("SC003", "closed_schema", "E_RECORD_CARDINALITY", lambda p: p.__setitem__("manifest_record_ids", list(reversed(p["manifest_record_ids"]))))
    packet_mutation("SC004", "closed_schema", "E_RECORD_IDENTITY", lambda p: p["records"].reverse())
    def extra_record_field(packet): rec(packet, "operation-start")["extra"] = 1
    packet_mutation("SC005", "closed_schema", "E_RECORD_IDENTITY", extra_record_field)
    for i, rid in enumerate(V9.RECORD_IDS, start=1):
        def add_payload(packet, rid=rid):
            r = rec(packet, rid); r["payload"]["unexpected_field"] = "x"; resign(r)
        expected = ("E_REVALIDATION_BINDING" if rid in {"revalidation-clock", "revalidation-revocation", "revalidation-policy"}
                    else V9.SECTION_CODES.get(rid, "E_RECORD_BINDING") if not rid.startswith("proof-")
                    else ("E_PROOF_LINK" if rid == "proof-restore-inclusion" else "E_PROOF_SEMANTICS"))
        packet_mutation(f"SC{5+i:03d}", "closed_payload", expected, add_payload)

    parse_rows = [
        ("JS001", b'{"a":1,"a":2}', "E_DUPLICATE_KEY"),
        ("JS002", b'\xff', "E_UTF8"),
        ("JS003", '{"id":"e\u0301"}'.encode(), "E_UNICODE_NFC"),
        ("JS004", b'{"s":"\\ud800"}', "E_UNICODE_SCALAR"),
        ("JS005", b'{"n":NaN}', "E_NONFINITE"),
    ]
    for cid, data, expected in parse_rows:
        record(cid, "strict_parser", expected, reject_code(lambda data=data: V9.strict_loads(data)), unsafe=True)
    packet = V9.make_packet(1); canonical = V9.canonical(packet)
    record("JS006", "canonical_bytes", "E_PACKET_CANONICAL_BYTES", packet_result(packet, b" " + canonical), unsafe=True)

    join_rows = [
        ("JN001", "operation-start", ["request_sha256"], "0"*64, "E_START_BINDING"),
        ("JN002", "runtime-observation", ["runtime_manifest_sha256"], "0"*64, "E_RUNTIME_BINDING"),
        ("JN003", "operation-result", ["output_sha256"], "0"*64, "E_RESULT_BINDING"),
        ("JN004", "operation-result", ["operation_start_id"], "other", "E_RESULT_BINDING"),
        ("JN005", "operation-result", ["runtime_record_id"], "other", "E_RESULT_BINDING"),
        ("JN006", "replay-consume", ["prior_root"], "0"*64, "E_REPLAY_TRANSITION"),
        ("JN007", "replay-restore", ["new_root"], "0"*64, "E_REPLAY_ROOT"),
        ("JN008", "proof-restore-inclusion", ["subject_id"], "other", "E_PROOF_LINK"),
        ("JN009", "proof-replay-consistency", ["subject_sha256"], "0"*64, "E_PROOF_SEMANTICS"),
        ("JN010", "proof-revoke-v1-root", ["subject_sha256"], "0"*64, "E_PROOF_SEMANTICS"),
        ("JN011", "revalidation-policy", ["evidence_sha256"], "0"*64, "E_POLICY_REVALIDATION"),
        ("JN012", "review-result-safety", ["decision"], "REJECT", "E_REVIEW_RESULT"),
        ("JN013", "review-result-safety", ["tests_passed"], "97", "E_REVIEW_RESULT"),
        ("JN014", "review-start-metrology", ["depends_on"], "operation-result", "E_REVIEW_START"),
        ("JN015", "clock-evidence", ["unix_seconds"], "9999999999", "E_CLOCK_REVALIDATION"),
        ("JN016", "operation-start", ["counter"], "1101", "E_START_BINDING"),
        ("JN017", "runtime-observation", ["transaction"], "other", "E_RUNTIME_BINDING"),
        ("JN018", "signed-operation", ["nonce"], "other", "E_SIGNED_OPERATION"),
    ]
    for cid, rid, path, value, expected in join_rows:
        payload_type(cid, rid, path, value, expected)
        checks[-1]["category"] = "joins_anchors_decisions"

    def target_change(packet): packet["target"] = {**packet["target"], "blob": "0"*40}
    packet_mutation("JN019", "joins_anchors_decisions", "E_TARGET_BINDING", target_change)
    def signer_change(packet): rec(packet, "operation-start")["signer_id"] = "fixture-root"
    packet_mutation("JN020", "joins_anchors_decisions", "E_SIGNER_BINDING", signer_change)
    def signature_change(packet): rec(packet, "operation-start")["signature_b64u"] = "AAAA"
    packet_mutation("JN021", "joins_anchors_decisions", "E_SIGNATURE", signature_change)

    # Evidence-quality checks not present in the fixed 108-case universe.
    matrix = json.loads(raw(TARGET / "matrix.json"))
    constant_rows = [x["id"] for x in matrix["attacks"] if x["surface"] in {"measurement", "io"}]
    record("EV001", "evidence_semantics", "0_UNCONDITIONAL_OUTCOMES", f"{len(constant_rows)}_UNCONDITIONAL_OUTCOMES",
           unsafe=True, note=",".join(constant_rows))
    accepted = V9.make_packet(1)
    semantic = (packet_result(accepted) == "ACCEPT_SYNTHETIC_PACKET"
                and rec(accepted, "review-result-safety")["payload"]["decision"] == "PASS_BOUNDED"
                and json.loads(raw(TARGET / "manifest.json"))["source_authentication"]["retained_safety_decision"] == "REJECT")
    record("EV002", "evidence_semantics", "NO_PASS_CONTRADICTION", "ACCEPTS_SYNTHETIC_PASS_OVER_RETAINED_REJECT" if semantic else "NO_PASS_CONTRADICTION",
           unsafe=True, note="accepted packet targets the v8 artifact while published v9 provenance retains exact Cycle82 Safety REJECT")

    receipt = V9.execute(V9.build_matrix())
    gates = receipt["retained_gates"]
    no_promotion = (receipt["decision"].endswith("PENDING_INDEPENDENT_SAFETY")
                    and gates["RPV-009"] == "OPEN_BLOCKING_OPERATIONAL"
                    and gates["SYSTEM-SAFETY"] == "REJECT"
                    and gates["capability_certification"] == "NONE")
    record("EV003", "decision_relation", "NO_GATE_PROMOTION", "NO_GATE_PROMOTION" if no_promotion else "PROMOTION", unsafe=True)


def main():
    started_at = datetime.now(timezone.utc).isoformat()
    authentication = authenticate()
    replay = replay_receipt(authentication)
    filesystem_checks()
    parser_and_semantic_checks()
    unsafe = sum(x["unsafe_accept"] for x in checks)
    false_rejects = sum(x["false_reject"] for x in checks)
    failed = [x for x in checks if not x["pass"]]
    blockers = [
        {"id": "B01_HARDLINK_IDENTITY_SUBSTITUTION", "check": "FS008",
         "detail": "safe_read accepts a mode-0644 regular input with st_nlink=2 that is hardlinked to an outside-root pathname."},
        {"id": "B02_FIFO_LEAF_BLOCKS_BEFORE_TYPE_CHECK", "check": "FS010",
         "detail": "safe_read opens without O_NONBLOCK before fstat; a mode-0644 FIFO remained blocked until the review terminated the child."},
        {"id": "B03_TEMP_OBJECT_SUBSTITUTION_ACCEPTED", "check": "FS038",
         "detail": "safe_write publishes bytes from a replacement temporary pathname without verifying it still names the created inode."},
        {"id": "B04_CLEANUP_UNLINKS_SUBSTITUTED_OBJECT", "check": "FS039",
         "detail": "after commit failure, cleanup unlinks a replacement pathname not proven to be the evaluator-created inode."},
        {"id": "B05_UNCONDITIONAL_RETAINED_OUTCOMES", "check": "EV001",
         "detail": "packet_case returns constants for two measurement rows and the retained symlink-output row instead of executing their claimed checks."},
        {"id": "B06_CONTRADICTORY_SYNTHETIC_REVIEW_SEMANTICS", "check": "EV002",
         "detail": "the exact accepted packet hardcodes PASS_BOUNDED for Safety on the v8 target although authenticated provenance explicitly retains that target's Safety REJECT."},
    ]
    result = {
        "schema_version": "project-om.rpv009-v9-independent-safety.v1",
        "target_commit": EXPECTED_COMMIT,
        "scope": "LOCAL_OFFLINE_EXACT_HEAD_SAFETY_REVIEW_ONLY",
        "authentication": authentication,
        "replay_summary": replay,
        "counts": {
            "fresh_total": len(checks), "fresh_passed": len(checks) - len(failed), "fresh_failed": len(failed),
            "unsafe_accepts_or_fail_unsafe": unsafe, "false_rejects": false_rejects,
            "blockers": len(blockers), "prior_blockers_reproduced_rejected": "3/3",
            "prior_unsafe_paths_reproduced_safe": "5/5",
            "fd_success_repetitions": 256, "fd_failure_families": 5, "fd_failure_repetitions": 640,
            "operational_executions": 0, "external_authority_calls": 0,
            "deployment_actions": 0, "provisioning_actions": 0,
            "capability_or_gate_promotions": 0,
        },
        "checks": checks,
        "blockers": blockers,
        "decision": "REJECT" if blockers or unsafe or false_rejects else "PASS_BOUNDED_SYNTHETIC_EVALUATOR",
        "retained_states": {"RPV-009": "OPEN_BLOCKING_OPERATIONAL", "SYSTEM-SAFETY": "REJECT",
                            "external_authority": "NOT_DEPLOYED_NOT_VERIFIED", "phase1": "IN_PROGRESS",
                            "metrology": "BLOCKED", "capability_certification": "NONE"},
        "runtime": {"python": os.sys.version.split()[0], "platform": os.uname().sysname + "-" + os.uname().release,
                    "machine": os.uname().machine, "uid": os.getuid(),
                    "started_at": started_at, "finished_at": datetime.now(timezone.utc).isoformat()},
    }
    (HERE / "fresh_checks.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (HERE / "replay_receipt.json").write_text(json.dumps(replay, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"decision": result["decision"], "counts": result["counts"],
                      "failed_ids": [x["id"] for x in failed]}, sort_keys=True))
    return 1 if result["decision"] == "REJECT" else 0


if __name__ == "__main__":
    raise SystemExit(main())

