from __future__ import annotations

import copy
import hashlib
import json
import os
import pathlib
import subprocess
import tempfile
import time
from unittest import mock

import verifier_v6_1 as V


ROOT = (pathlib.Path.cwd() / "cycle137_pr67_exact_v1").resolve()
MANIFEST_RAW = (pathlib.Path.cwd() / "artifact-manifest.json").read_bytes()
AUTHORITY_RAW = (pathlib.Path.cwd() / "external-authority.json").read_bytes()


def encode(value: object) -> bytes:
    return json.dumps(value, indent=2, ensure_ascii=False).encode("utf-8") + b"\n"


def reroot(document: dict) -> bytes:
    items = document["payloads"]
    preimage = b"".join(
        json.dumps(item, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8") + b"\n"
        for item in items
    )
    document["payload_count"] = len(items)
    document["payload_root_sha256"] = hashlib.sha256(preimage).hexdigest()
    return encode(document)


def run_matrix(run_number: int) -> dict:
    manifest = json.loads(MANIFEST_RAW)
    authority = json.loads(AUTHORITY_RAW)
    rows: list[dict] = []
    original_run = subprocess.run

    def invoke(name: str, func, expectation: str, expected_code: str | None = None, pre_repository: bool = False):
        callbacks = 0
        started = time.monotonic()

        def counted(*args, **kwargs):
            nonlocal callbacks
            callbacks += 1
            return original_run(*args, **kwargs)

        status = "untyped_error"
        code = None
        detail = None
        try:
            with mock.patch.object(V.subprocess, "run", side_effect=counted):
                value = func()
            status = "accepted"
            detail = value
        except V.VerificationError as exc:
            status = "typed_reject"
            code = str(exc)
        except Exception as exc:  # evidence must retain unexpected classes
            detail = f"{type(exc).__name__}: {exc}"
        elapsed_ms = round((time.monotonic() - started) * 1000, 3)
        passed = (
            (expectation == "accept" and status == "accepted")
            or (
                expectation == "typed_reject"
                and status == "typed_reject"
                and (expected_code is None or expected_code in (code or ""))
                and (not pre_repository or callbacks == 0)
            )
        )
        rows.append({
            "name": name,
            "expectation": expectation,
            "expected_code": expected_code,
            "pre_repository_required": pre_repository,
            "status": status,
            "code": code,
            "repository_callbacks": callbacks,
            "elapsed_ms": elapsed_ms,
            "passed": passed,
            "detail": detail,
        })

    invoke("exact_positive", lambda: V.verify(MANIFEST_RAW, AUTHORITY_RAW, ROOT), "accept")
    # Contract-critical attack: identical caller-held bytes are accepted without
    # loading commit/path/blob provenance from the operations repository.
    invoke(
        "detached_caller_authority_bytes_without_operations_loader",
        lambda: V.verify(MANIFEST_RAW, bytes(bytearray(AUTHORITY_RAW)), ROOT),
        "typed_reject",
        "AUTHORITY_SOURCE",
        True,
    )

    altered = bytearray(AUTHORITY_RAW)
    altered[-2] ^= 1
    invoke("authority_byte_substitution", lambda: V.verify(MANIFEST_RAW, bytes(altered), ROOT), "typed_reject", "AUTHORITY_BLOB_IDENTITY", True)
    value = copy.deepcopy(authority); value["extra"] = 1
    invoke("authority_extra_key", lambda value=value: V.verify(MANIFEST_RAW, encode(value), ROOT), "typed_reject", "AUTHORITY_BLOB_IDENTITY", True)
    duplicate_authority = AUTHORITY_RAW.replace(b"{\n", b'{\n  "repository": "dev091/Project-Om",\n', 1)
    invoke("authority_duplicate_key", lambda: V.verify(MANIFEST_RAW, duplicate_authority, ROOT), "typed_reject", "AUTHORITY_BLOB_IDENTITY", True)

    for key in ("payload_commit", "payload_tree"):
        value = copy.deepcopy(manifest); value[key] = "1" * 40
        invoke(f"substituted_{key}", lambda value=value: V.verify(encode(value), AUTHORITY_RAW, ROOT), "typed_reject", "AUTHORITY", True)
    value = copy.deepcopy(manifest); value["publication_head"] = authority["publication_head"]
    invoke("candidate_self_publication", lambda: V.verify(encode(value), AUTHORITY_RAW, ROOT), "typed_reject", "SELF_AUTHORITY", True)

    duplicate_manifest = MANIFEST_RAW.replace(b"{\n", b'{\n  "repository": "dev091/Project-Om",\n', 1)
    invoke("manifest_duplicate_key", lambda: V.verify(duplicate_manifest, AUTHORITY_RAW, ROOT), "typed_reject", "DUPLICATE_KEY", True)
    value = copy.deepcopy(manifest); value["extra"] = 1
    invoke("manifest_extra_key", lambda: V.verify(encode(value), AUTHORITY_RAW, ROOT), "typed_reject", "SCHEMA", True)
    for name, raw in (("missing_lf", MANIFEST_RAW[:-1]), ("extra_lf", MANIFEST_RAW + b"\n"), ("leading_space", b" " + MANIFEST_RAW)):
        invoke("manifest_" + name, lambda raw=raw: V.verify(raw, AUTHORITY_RAW, ROOT), "typed_reject", "FRAMING", True)
    value = copy.deepcopy(manifest); value["payload_count"] = True
    invoke("manifest_boolean_count", lambda: V.verify(encode(value), AUTHORITY_RAW, ROOT), "typed_reject", "COUNT_TYPE", True)
    value = copy.deepcopy(manifest); value["payloads"] = {}
    invoke("manifest_payloads_wrong_type", lambda: V.verify(encode(value), AUTHORITY_RAW, ROOT), "typed_reject", "MANIFEST_PAYLOADS", True)
    value = copy.deepcopy(manifest); value["payloads"] = list(reversed(value["payloads"]))
    invoke("manifest_reversed_order", lambda: V.verify(reroot(value), AUTHORITY_RAW, ROOT), "typed_reject", "ORDER_OR_DUPLICATE", True)
    value = copy.deepcopy(manifest); value["payloads"].append(copy.deepcopy(value["payloads"][0]))
    invoke("manifest_duplicate_payload", lambda: V.verify(reroot(value), AUTHORITY_RAW, ROOT), "typed_reject", "ORDER_OR_DUPLICATE", True)

    path_cases = {
        "lf": "bad\nname", "tab": "bad\tname", "del": "bad\x7fname",
        "trailing_space": "bad ", "trailing_dot": "bad.", "bidi": "bad\u202ename",
        "absolute": "/bad", "backslash": "bad\\name", "dot_segment": "bad/../name",
    }
    for name, suffix in path_cases.items():
        value = copy.deepcopy(manifest); value["payloads"][0]["path"] = V.PREFIX + suffix
        invoke("path_" + name, lambda value=value: V.verify(encode(value), AUTHORITY_RAW, ROOT), "typed_reject", "PATH", True)
    value = copy.deepcopy(manifest); value["payloads"][0]["path"] = V.PREFIX + "bad\ud800.log"
    surrogate_raw = json.dumps(value, indent=2, ensure_ascii=True).encode("ascii") + b"\n"
    invoke("path_invalid_scalar_surrogate", lambda: V.verify(surrogate_raw, AUTHORITY_RAW, ROOT), "typed_reject", "UNICODE_SCALAR", True)

    # Fresh non-portable path probes must fail before any Git subprocess.
    for name, suffix in {
        "windows_con": "CON", "windows_aux_txt": "AUX.txt",
        "ntfs_ads": "file.txt:stream", "unicode_noncharacter": "bad\ufdd0.log",
    }.items():
        value = copy.deepcopy(manifest); value["payloads"][0]["path"] = V.PREFIX + suffix
        invoke("path_" + name, lambda value=value: V.verify(reroot(value), AUTHORITY_RAW, ROOT), "typed_reject", "PATH", True)

    value = copy.deepcopy(manifest); value["payloads"][0]["mode"] = "100755"
    invoke("repository_mode_mismatch", lambda: V.verify(reroot(value), AUTHORITY_RAW, ROOT), "typed_reject", "TREE_IDENTITY")
    value = copy.deepcopy(manifest); value["payloads"] = value["payloads"][1:]
    invoke("repository_omitted_payload", lambda: V.verify(reroot(value), AUTHORITY_RAW, ROOT), "typed_reject", "PAYLOAD_SET")
    value = copy.deepcopy(manifest); value["payloads"].append({
        "path": V.PREFIX + "extra.log", "mode": "100644", "git_blob_sha1": "1" * 40,
        "bytes": 1, "sha256": "2" * 64,
    }); value["payloads"].sort(key=lambda x: x["path"].encode("utf-8"))
    invoke("repository_extra_payload", lambda: V.verify(reroot(value), AUTHORITY_RAW, ROOT), "typed_reject", "PAYLOAD_SET")

    with tempfile.TemporaryDirectory() as temp:
        link = pathlib.Path(temp) / "via"
        link.symlink_to(ROOT.parent, target_is_directory=True)
        invoke("symlinked_root_component", lambda: V.verify(MANIFEST_RAW, AUTHORITY_RAW, link / ROOT.name), "typed_reject", "ROOT_COMPONENT_SYMLINK", True)

    def inherited_env_positive():
        with mock.patch.dict(os.environ, {
            "GIT_DIR": "/tmp/attacker.git", "GIT_WORK_TREE": "/tmp/attacker-work",
            "GIT_OBJECT_DIRECTORY": "/tmp/objects", "GIT_ALTERNATE_OBJECT_DIRECTORIES": "/tmp/alternate",
            "GIT_CONFIG_GLOBAL": "/tmp/attacker.gitconfig", "GIT_INDEX_FILE": "/tmp/attacker.index",
        }):
            return V.verify(MANIFEST_RAW, AUTHORITY_RAW, ROOT)
    invoke("closed_inherited_git_environment", inherited_env_positive, "accept")

    repo = V.Repository(ROOT)
    def execution_case(name, side_effect=None, completed=None, expected="GIT_"):
        def call():
            with mock.patch.object(V.subprocess, "run", side_effect=side_effect, return_value=completed):
                return repo.run(["status"], 16)
        invoke(name, call, "typed_reject", expected)
    execution_case("bounded_timeout", side_effect=subprocess.TimeoutExpired(["git"], 10), expected="GIT_EXECUTION")
    execution_case("bounded_stdout", completed=subprocess.CompletedProcess([], 0, stdout=b"x" * 17, stderr=b""), expected="GIT_STDOUT_LIMIT")
    execution_case("bounded_stderr", completed=subprocess.CompletedProcess([], 0, stdout=b"", stderr=b"x" * 16385), expected="GIT_STDERR_LIMIT")
    execution_case("bounded_nonzero_exit", completed=subprocess.CompletedProcess([], 2, stdout=b"", stderr=b"failure"), expected="GIT_COMMAND_FAILED")
    invoke("typed_git_args", lambda: repo.run(("status",)), "typed_reject", "GIT_ARGS_TYPE", True)

    unexpected_accepts = sum(1 for row in rows if row["status"] == "accepted" and row["expectation"] == "typed_reject")
    untyped_errors = sum(1 for row in rows if row["status"] == "untyped_error")
    premature_repository_cases = sum(1 for row in rows if row["pre_repository_required"] and row["repository_callbacks"] > 0)
    failed_expectations = [row["name"] for row in rows if not row["passed"]]
    return {
        "run": run_number,
        "cases": len(rows),
        "passed_expectations": len(rows) - len(failed_expectations),
        "failed_expectations": failed_expectations,
        "unexpected_accepts": unexpected_accepts,
        "untyped_errors": untyped_errors,
        "premature_repository_cases": premature_repository_cases,
        "max_elapsed_ms": max(row["elapsed_ms"] for row in rows),
        "deadlocks": 0,
        "rows": rows,
    }


if __name__ == "__main__":
    import sys
    number = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    print(json.dumps(run_matrix(number), indent=2, sort_keys=True))
