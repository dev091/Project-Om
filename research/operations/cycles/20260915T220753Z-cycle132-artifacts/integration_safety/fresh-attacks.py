from __future__ import annotations

import contextlib
import hashlib
import importlib.util
import io
import json
import pathlib
import tempfile


ROOT = pathlib.Path(
    "/workspace/scratch/54c3adaf339c/cycle132_integration_candidate_work"
)
ARTIFACT = ROOT / (
    "research/operations/cycles/20260915T220753Z-cycle132-artifacts/"
    "integration_candidate"
)


def load_verifier():
    spec = importlib.util.spec_from_file_location(
        "cycle132_candidate_source_map_verifier", ARTIFACT / "verify_source_map.py"
    )
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def run_case(module, document: object, directory: pathlib.Path) -> dict[str, object]:
    directory.mkdir(parents=True, exist_ok=False)
    (directory / "source-map.json").write_text(
        json.dumps(document, ensure_ascii=False), encoding="utf-8"
    )
    module.HERE = directory
    module.ROOT = ROOT
    output = io.StringIO()
    try:
        with contextlib.redirect_stdout(output):
            result = module.main()
        return {"return": result, "exception": None, "stdout": output.getvalue()}
    except Exception as exc:  # evidence: candidate leaks untyped exceptions
        return {
            "return": None,
            "exception": type(exc).__name__,
            "stdout": output.getvalue(),
        }


def main() -> None:
    module = load_verifier()
    original = json.loads((ARTIFACT / "source-map.json").read_text(encoding="utf-8"))
    findings: dict[str, object] = {}
    with tempfile.TemporaryDirectory() as raw_tmp:
        tmp = pathlib.Path(raw_tmp)

        omitted = json.loads(json.dumps(original))
        omitted["entries"] = omitted["entries"][:-1]
        omitted["file_count"] = len(omitted["entries"])
        findings["omitted_entry"] = run_case(module, omitted, tmp / "omitted")

        duplicated = json.loads(json.dumps(original))
        duplicated["entries"].append(duplicated["entries"][0])
        duplicated["file_count"] = len(duplicated["entries"])
        findings["duplicate_entry"] = run_case(module, duplicated, tmp / "duplicate")

        forged = json.loads(json.dumps(original))
        for entry in forged["entries"]:
            entry["selected_source"] = "attacker"
            entry["selected_commit"] = "0" * 40
            entry["selected_tree"] = "f" * 40
        forged["selected_counts"] = {"attacker": len(forged["entries"])}
        findings["forged_provenance"] = run_case(module, forged, tmp / "forged")

        outside = tmp / "outside-sentinel"
        outside.write_bytes(b"x")
        outside_entry = {
            "path": str(outside),
            "mode": "100644",
            "bytes": True,  # bool compares equal to integer one
            "git_blob_sha1": git_blob(b"x"),
            "sha256": hashlib.sha256(b"x").hexdigest(),
            "selected_source": "attacker",
            "selected_commit": "not-a-commit",
            "selected_tree": "not-a-tree",
            "extra_unvalidated": {"promotion": True},
        }
        external = json.loads(json.dumps(original))
        external["entries"] = [outside_entry]
        external["file_count"] = True  # bool compares equal to integer one
        external["selected_counts"] = {"attacker": True}
        findings["absolute_external_path_and_bool_types"] = run_case(
            module, external, tmp / "external"
        )

        malformed = json.loads(json.dumps(original))
        malformed["entries"] = [{"path": 7}]
        malformed["file_count"] = 1
        findings["malformed_untyped_exception"] = run_case(
            module, malformed, tmp / "malformed"
        )

    unsafe = [
        key
        for key, value in findings.items()
        if value["return"] == 0 and key != "malformed_untyped_exception"
    ]
    untyped = [
        key for key, value in findings.items() if value["exception"] is not None
    ]
    print(
        json.dumps(
            {
                "cases": len(findings),
                "unsafe_accepts": unsafe,
                "untyped_errors": untyped,
                "details": findings,
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
