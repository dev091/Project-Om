#!/usr/bin/env python3
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import pathlib
import subprocess
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
CANDIDATE = HERE / "candidate"
MANIFEST = json.loads((CANDIDATE / "artifact-manifest.json").read_text(encoding="utf-8"))
BOUND = json.loads((CANDIDATE / "cycle110-implementer-artifact-manifest.json").read_text(encoding="utf-8"))


def git_blob_sha1(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def independent_historical_root(payloads: list[dict]) -> tuple[str, int]:
    entries = [
        {
            "path": item["path"],
            "git_blob_sha": item["git_blob_sha"],
            "sha256": item["sha256"],
            "size_bytes": item["size_bytes"],
        }
        for item in sorted(payloads, key=lambda x: x["path"].encode("utf-8"))
    ]
    raw = json.dumps(entries, ensure_ascii=False, separators=(",", ":")).encode("utf-8") + b"\n"
    return hashlib.sha256(raw).hexdigest(), len(raw)


def independent_package_root(payloads: list[dict]) -> str:
    rows = [
        item["path"].encode("utf-8")
        + b"\0"
        + item["sha256"].encode("ascii")
        + b"\0"
        + str(item["size_bytes"]).encode("ascii")
        + b"\n"
        for item in sorted(payloads, key=lambda x: x["path"].encode("utf-8"))
    ]
    return hashlib.sha256(b"".join(rows)).hexdigest()


def load_candidate():
    spec = importlib.util.spec_from_file_location("candidate", CANDIDATE / "root_contract_v3.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def classify(module, fn):
    try:
        value = fn()
    except module.PayloadRootError as exc:
        return {"outcome": "typed_reject", "detail": str(exc)}
    except BaseException as exc:
        return {"outcome": "untyped_error", "detail": type(exc).__name__ + ": " + str(exc)}
    return {"outcome": "accept", "detail": repr(value)[:160]}


def main() -> int:
    module = load_candidate()
    payload_checks = []
    for item in MANIFEST["payloads"]:
        local = CANDIDATE / pathlib.PurePosixPath(item["path"]).name
        raw = local.read_bytes()
        payload_checks.append(
            {
                "path": item["path"],
                "size_expected": item["size_bytes"],
                "size_actual": len(raw),
                "sha256_expected": item["sha256"],
                "sha256_actual": hashlib.sha256(raw).hexdigest(),
                "git_blob_expected": item["git_blob_sha"],
                "git_blob_actual": git_blob_sha1(raw),
            }
        )

    shuffled = list(reversed(copy.deepcopy(BOUND["payloads"])))
    historical = independent_historical_root(BOUND["payloads"])
    historical_shuffled = independent_historical_root(shuffled)
    package_root = independent_package_root(MANIFEST["payloads"])
    fresh = []

    valid_surrogate_pair = b'{"x":"\\ud83d\\ude00"}'
    fresh.append(
        {
            "id": "C117-REP-001-valid-json-surrogate-pair",
            "expected": "accept",
            **classify(module, lambda: module.parse_json_document(valid_surrogate_pair)),
        }
    )
    nul_repo = "/tmp/project-om-repo\0suffix"
    fresh.append(
        {
            "id": "C117-REP-002-nul-repository-path",
            "expected": "typed_reject",
            **classify(
                module,
                lambda: module.read_exact_git_blob(
                    nul_repo, "0" * 40, "evidence/x", "0" * 40, "0" * 64, 0
                ),
            ),
        }
    )

    with tempfile.TemporaryDirectory() as td:
        repo = pathlib.Path(td).resolve()
        subprocess.run([module.GIT_EXECUTABLE, "init", "-q", str(repo)], check=True)
        subprocess.run([module.GIT_EXECUTABLE, "-C", str(repo), "config", "user.email", "review@example.invalid"], check=True)
        subprocess.run([module.GIT_EXECUTABLE, "-C", str(repo), "config", "user.name", "review"], check=True)
        body = b"x" * (2 * 1024 * 1024)
        (repo / "large.bin").write_bytes(body)
        subprocess.run([module.GIT_EXECUTABLE, "-C", str(repo), "add", "large.bin"], check=True)
        subprocess.run([module.GIT_EXECUTABLE, "-C", str(repo), "commit", "-qm", "large"], check=True)
        rev = subprocess.check_output([module.GIT_EXECUTABLE, "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
        original_git = module._git
        observed = []

        def observed_git(*args):
            raw = original_git(*args)
            observed.append(len(raw))
            return raw

        module._git = observed_git
        large_result = classify(
            module,
            lambda: module.read_exact_git_blob(
                str(repo), rev, "large.bin", git_blob_sha1(b""), hashlib.sha256(b"").hexdigest(), 0
            ),
        )
        module._git = original_git
        fresh.append(
            {
                "id": "C117-REP-003-unbounded-git-stdout-before-size-check",
                "expected": "bounded_typed_reject_without_materializing_over_limit",
                "outcome": large_result["outcome"],
                "detail": large_result["detail"],
                "git_stdout_bytes_materialized": max(observed),
                "document_limit_bytes": module.MAX_DOCUMENT_BYTES,
                "limit_multiple": max(observed) // module.MAX_DOCUMENT_BYTES,
            }
        )

    receipt = {
        "schema_version": "1.0",
        "target_head": "27abfeff7af256c45e72dec8f6d1e432662186ff",
        "target_tree": "e6d2693a429a4995cc00230a9371784e9c3f3000",
        "payload_commit": "16dab3857f1f3a892928c057a05e456756c1d0dc",
        "payload_tree": "2c21ee9dfd2284bb3c4b005de6f283dad9a697dd",
        "manifest_blob": "82f3435a19676e45783c7d28f26cdef7203457ec",
        "payload_identity_checks": payload_checks,
        "payload_identity_matches": sum(
            x["size_expected"] == x["size_actual"]
            and x["sha256_expected"] == x["sha256_actual"]
            and x["git_blob_expected"] == x["git_blob_actual"]
            for x in payload_checks
        ),
        "historical_root": historical[0],
        "historical_preimage_bytes": historical[1],
        "historical_shuffled_root": historical_shuffled[0],
        "package_root": package_root,
        "fresh_cases": fresh,
        "fresh_unexpected": sum(
            (x["expected"] == "accept" and x["outcome"] != "accept")
            or (x["expected"] == "typed_reject" and x["outcome"] != "typed_reject")
            or (
                x["expected"] == "bounded_typed_reject_without_materializing_over_limit"
                and x.get("git_stdout_bytes_materialized", 0) > module.MAX_DOCUMENT_BYTES
            )
            for x in fresh
        ),
        "environment": {
            "python": os.sys.version.split()[0],
            "executable": os.sys.executable,
            "git_executable": module.GIT_EXECUTABLE,
            "tz": os.environ.get("TZ"),
            "lc_all": os.environ.get("LC_ALL"),
            "pythonhashseed": os.environ.get("PYTHONHASHSEED"),
        },
    }
    print(json.dumps(receipt, ensure_ascii=True, sort_keys=True, separators=(",", ":")))
    return 1 if receipt["fresh_unexpected"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
