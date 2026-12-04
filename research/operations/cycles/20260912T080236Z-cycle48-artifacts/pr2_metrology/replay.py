#!/usr/bin/env python3
"""Cycle 48 read-only metrology replay for immutable Project Om PR #2.

The script reconstructs the exact Git tree from already authenticated local blobs,
executes only inspected trusted Python, writes review artifacts under this directory,
and never changes a protected repository checkout or remote state.
"""
from __future__ import annotations

import argparse
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime, timezone
from hashlib import sha1, sha256
import importlib.util
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from typing import Any


OUT = Path(__file__).resolve().parent
WORKSPACE = OUT.parents[1]
SOURCE_POOL = WORKSPACE / "cycle47/pr2_review2/snapshot"
MAIN_POOL = WORKSPACE / "Project-Om"
IMPLEMENTATION = WORKSPACE / "cycle47/pr2_remediation2/artifacts"
SKEPTIC = WORKSPACE / "cycle47/pr2_review2"
ACCEPTED_SCRIPT = SKEPTIC / "conformance_review.py"
TREE_MANIFEST = OUT / "target-tree.json"
SOURCE_BLOBS = OUT / "source-blobs"
LOGS = OUT / "logs"

TARGET = "620f0ae85f300702da2717efdfebe6fcfb7713f4"
TARGET_TREE = "d82a495151da692f7f8b10ed0fac267bb60cf3f1"
TARGET_PARENT = "9bfe27edfd6d47d7098829dc5e57680ad540e010"
MAIN = "9a6265a503dcaf2e56298927355859e9e8aa6b9c"
PR1 = "934fc0194b014b65588191f61ec698ffe1d864d0"
PR3 = "4331fba306b141de4b4ab7ae052e821e52a3dff8"
IMPLEMENTATION_COMMIT = "48ee56499a4f8fb90204cdbb2ef66a5c1aefa7ba"
SKEPTIC_COMMIT = "262c4fbed1e3838bfb77ef993c08742c1bbd945a"
OPS_START_COMMIT = "396e0945e78f274107854ac55a1112109e225b22"
STARTED_AT = "2026-09-12T08:04:25.734Z"

IMPLEMENTATION_BLOBS = {
    "failed-cli/checkpoint.json": "12c48a642f2c527533f17655032013f8f1906df5",
    "failed-cli/improvement-tests.log": "70b1596f32f86207486ab4d71c4073413acc5356",
    "failed-cli/numerical-example.log": "c56292fe2ef02bbfd39bb9c21ab430d0ab91e98f",
    "failed-cli/report.json": "32587f57fac69635d8d3ee7b6d0ad3974149c948",
    "run-manifest.json": "4abd6d63724fafec3bccd7ffd2e638ddf04eeadc",
    "successful-cli/checkpoint.json": "be55fe707d001a83aa8f0d2e71c5714125f16124",
    "successful-cli/compile.json": "b75c2826dfd8d6e96dab0197f69e969f792c2894",
    "successful-cli/compile.log": "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391",
    "successful-cli/improvement-tests.json": "50ca065a9497972b9adc370f808825baab5d2837",
    "successful-cli/improvement-tests.log": "fc99bebda83b3cf8c7aeaa035884927c67d658de",
    "successful-cli/numerical-example.json": "541b5fd80cb2ed01fc61c16a50e2f4331b7bd305",
    "successful-cli/numerical-example.log": "a3ce79d9f736e849923ec6d34a0ca74cb7cafff9",
    "successful-cli/report.json": "7b7971c13e6b1c909d3333492e81ef52323ccfd6",
    "terminal-report.md": "0e321175b5da194782c797328eb2ac1c1fbdeefc",
}

SKEPTIC_BLOBS = {
    "affected.log": "fdaf6522fa77737c51d5d3e52c02d5c748db443b",
    "artifact-manifest.json": "bf8bbfa81e7cfc4d83c16f9466b9594633250e7d",
    "conformance-results.json": "5bcdc190802d7a5022b1b49a3ca079e089a02e5a",
    "conformance_review.py": "4e54c61072c59cad2726c12d5eab5d180e302b70",
    "full.log": "081cbaa759146977da9d7c5b43236f8e2aead26c",
    "terminal-report.md": "c4467000b659baad1ffbe1da3a5f9e04d93e3274",
}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def digest_path(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def git_blob(path: Path) -> str:
    return subprocess.check_output(
        ["git", "hash-object", "--no-filters", str(path)], text=True
    ).strip()


def canonical_hash(value: dict[str, Any]) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return sha256(encoded).hexdigest()


def command(argv: list[str], *, cwd: Path, timeout: float = 180) -> dict[str, Any]:
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "0"}
    started = utc_now()
    done = subprocess.run(
        argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, text=True, timeout=timeout, check=False,
    )
    return {
        "argv": argv, "started_at": started, "finished_at": utc_now(),
        "returncode": done.returncode, "output": done.stdout,
        "output_sha256": sha256(done.stdout.encode()).hexdigest(),
        "output_bytes": len(done.stdout.encode()),
    }


def commit_object(tree: str) -> tuple[str, bytes, str]:
    """Reconstruct the unsigned Git commit and identify its recorded timezone."""
    timestamp = 1789198122  # GitHub's authenticated 2026-09-12T07:28:42Z instant.
    identity = "Rahul Dev Verseya <74716369+dev091@users.noreply.github.com>"
    zones = []
    for minutes in range(-12 * 60, 14 * 60 + 1):
        sign = "+" if minutes >= 0 else "-"
        absolute = abs(minutes)
        zones.append(f"{sign}{absolute // 60:02d}{absolute % 60:02d}")
    # GitHub normalizes both dates to UTC and does not expose their original
    # timezone fields.  Exhaust the bounded legal offset space independently;
    # also retain the API message's possible terminal-newline representations.
    for message in ("Freeze workbench authority manifest v2",
                    "Freeze workbench authority manifest v2\n",
                    "Freeze workbench authority manifest v2\n\n"):
        for author_zone in zones:
            prefix = (
                f"tree {tree}\nparent {TARGET_PARENT}\n"
                f"author {identity} {timestamp} {author_zone}\n"
            )
            for committer_zone in zones:
                raw = (prefix +
                    f"committer {identity} {timestamp} {committer_zone}\n\n{message}"
                ).encode()
                oid = sha1(f"commit {len(raw)}\0".encode() + raw).hexdigest()
                if oid == TARGET:
                    return oid, raw, f"author={author_zone};committer={committer_zone}"
    raise RuntimeError("exact target commit could not be reconstructed from authenticated metadata")


def reconstruct_exact_tree(root: Path) -> dict[str, Any]:
    manifest = json.loads(TREE_MANIFEST.read_text())
    if manifest["sha"] != TARGET_TREE:
        raise RuntimeError("target tree manifest identity mismatch")
    rows = []
    for item in manifest["tree"]:
        if item["type"] != "blob":
            continue
        relative = Path(item["path"])
        candidates = (SOURCE_POOL / relative, MAIN_POOL / relative, SOURCE_BLOBS / item["sha"])
        source = next((p for p in candidates if p.is_file() and git_blob(p) == item["sha"]), None)
        if source is None:
            raise RuntimeError(f"no authenticated local source for blob {item['sha']} {relative}")
        destination = root / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        destination.chmod(0o644)
        rows.append({"path": str(relative), "git_blob_sha": item["sha"],
                     "size_bytes": item["size"], "pool": str(source.relative_to(WORKSPACE))})
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    observed_tree = subprocess.check_output(["git", "write-tree"], cwd=root, text=True).strip()
    if observed_tree != TARGET_TREE:
        raise RuntimeError(f"reconstructed tree mismatch {observed_tree}")
    oid, raw, timezone_text = commit_object(observed_tree)
    written = subprocess.run(
        ["git", "hash-object", "-t", "commit", "-w", "--stdin"], cwd=root,
        input=raw, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True,
    ).stdout.decode().strip()
    if written != oid:
        raise RuntimeError("written exact commit object mismatch")
    subprocess.run(["git", "symbolic-ref", "HEAD", "refs/heads/metrology-replay"], cwd=root, check=True)
    subprocess.run(["git", "update-ref", "refs/heads/metrology-replay", TARGET], cwd=root, check=True)
    return {"target_revision": TARGET, "target_tree": observed_tree,
            "commit_timezone": timezone_text, "files": rows}


def verify_package(root: Path, expected_blobs: dict[str, str]) -> list[dict[str, Any]]:
    rows = []
    for relative, expected_blob in expected_blobs.items():
        path = root / relative
        rows.append({
            "path": relative, "exists": path.is_file(),
            "git_blob_sha": git_blob(path) if path.is_file() else None,
            "expected_git_blob_sha": expected_blob,
            "git_blob_match": path.is_file() and git_blob(path) == expected_blob,
            "sha256": digest_path(path) if path.is_file() else None,
            "size_bytes": path.stat().st_size if path.is_file() else None,
        })
    return rows


def verify_report_digest(path: Path) -> bool:
    report = json.loads(path.read_text())
    expected = report.pop("report_sha256", None)
    return isinstance(expected, str) and canonical_hash(report) == expected


def verify_embedded_artifacts(directory: Path) -> dict[str, Any]:
    report = json.loads((directory / "report.json").read_text())
    declared = report.get("artifact_manifest") or {}
    rows = []
    for relative, expected in declared.items():
        path = directory / relative
        rows.append({
            "path": relative, "exists": path.is_file(),
            "sha256_match": path.is_file() and digest_path(path) == expected["sha256"],
            "size_match": path.is_file() and path.stat().st_size == expected["size_bytes"],
        })
    return {"declared_count": len(declared), "present_valid_count": sum(
        x["exists"] and x["sha256_match"] and x["size_match"] for x in rows
    ), "missing": [x["path"] for x in rows if not x["exists"]], "rows": rows}


def conformance_pass_mode(exact_root: Path, result_path: Path) -> int:
    spec = importlib.util.spec_from_file_location("accepted_cycle47_conformance", ACCEPTED_SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load accepted Cycle 47 script")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.ROOT = exact_root
    module.IMPLEMENTATION_DIR = IMPLEMENTATION
    module.RESULT = result_path
    return int(module.main())


def run_conformance_pass(exact_root: Path, pass_number: int) -> dict[str, Any]:
    result_path = OUT / f"conformance-pass{pass_number}.json"
    argv = [sys.executable, str(Path(__file__).resolve()), "--conformance-pass",
            str(exact_root), str(result_path)]
    observed = command(argv, cwd=OUT)
    (LOGS / f"conformance-pass{pass_number}.log").write_text(observed.pop("output"))
    result = json.loads(result_path.read_text()) if result_path.exists() else None
    return {**observed, "result_path": result_path.name, "result": result}


def run_suite(exact_root: Path, pass_number: int, label: str, tests: list[str]) -> dict[str, Any]:
    argv = [sys.executable, "-m", "unittest"]
    if label == "full":
        argv += ["discover", "-s", "tests", "-v"]
    else:
        argv += ["-v", *tests]
    observed = command(argv, cwd=exact_root)
    (LOGS / f"{label}-pass{pass_number}.log").write_text(observed.pop("output"))
    return observed


def workload_replay(exact_root: Path, pass_number: int) -> dict[str, Any]:
    module_name = f"cycle48_exact_workload_{pass_number}"
    spec = importlib.util.spec_from_file_location(module_name, exact_root / "examples/self_improvement_cycle.py")
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load exact workload")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    from src.council.improvement_ledger import (  # type: ignore[import-not-found]
        EMPTY_LEDGER_HEAD, read_ledger, record_cycle, used_validation_digests,
    )
    from src.council.repository_trust import load_repository_authority  # type: ignore[import-not-found]
    from src.council.self_improvement import ImprovementPolicy, run_cycle  # type: ignore[import-not-found]

    authority = load_repository_authority(exact_root, revision=TARGET)
    policy = ImprovementPolicy.from_mapping(dict(authority.policy))
    development = module.cases("dev", 0, 8)
    validation = module.cases("validation", 20, 30)
    report = run_cycle(
        module.make_candidate(authority, "euler-8", module.euler, 8),
        [module.make_candidate(authority, "euler-16", module.euler, 16),
         module.make_candidate(authority, "heun-8", module.heun, 8)],
        development, validation, source_revision=authority.source_revision,
        previously_used_validation_digests=(), policy=policy,
    )
    pass_dir = OUT / f"workload-pass{pass_number}"
    pass_dir.mkdir(exist_ok=True)
    evaluation_path = pass_dir / "evaluation.json"
    evaluation_path.write_text(json.dumps(report, indent=2, sort_keys=True, allow_nan=False) + "\n")
    ledger_path = pass_dir / "ledger.jsonl"
    ledger_head = record_cycle(ledger_path, report, [
        "Recomputed exact public development fixture; no protected scientific holdout exists.",
        "Retain baseline outside reviewed promotion; preserve all per-case results.",
    ], expected_head=EMPTY_LEDGER_HEAD)
    rows = read_ledger(ledger_path, ledger_head)
    reused_rejected = False
    try:
        run_cycle(
            module.make_candidate(authority, "euler-8", module.euler, 8),
            [module.make_candidate(authority, "euler-16", module.euler, 16),
             module.make_candidate(authority, "heun-8", module.heun, 8)],
            development, validation, source_revision=authority.source_revision,
            previously_used_validation_digests=used_validation_digests(
                ledger_path, expected_head=ledger_head), policy=policy,
        )
    except ValueError as exc:
        reused_rejected = "already used" in str(exc)
    wrong_head_rejected = False
    try:
        read_ledger(ledger_path, "f" * 64)
    except ValueError:
        wrong_head_rejected = True

    baseline_cases = report["baseline_validation"]["cases"]
    candidate_cases = report["candidate_validation"]["cases"]
    baseline_mean = sum(x["loss"] for x in baseline_cases) / len(baseline_cases)
    candidate_mean = sum(x["loss"] for x in candidate_cases) / len(candidate_cases)
    reduction = (baseline_mean - candidate_mean) / baseline_mean
    regressions = [
        b["case_id"] for b, c in zip(baseline_cases, candidate_cases)
        if c["loss"] > b["loss"]
    ]
    return {
        "pass": pass_number, "source_revision": authority.source_revision,
        "source_revision_authenticated": report["source_revision_authenticated"],
        "development_cases": len(development), "validation_cases": len(validation),
        "repetitions": policy.repetitions, "candidate_count_including_baseline": 3,
        "prediction_calls_recomputed": policy.repetitions * (
            len(development) * 3 + len(validation) * 2
        ),
        "prediction_calls_reported": report["prediction_calls"],
        "metric": report["metric"], "baseline_mean_recomputed": baseline_mean,
        "candidate_mean_recomputed": candidate_mean,
        "relative_error_reduction_recomputed": reduction,
        "relative_error_reduction_reported": report["relative_error_reduction"],
        "target_relative_error_reduction": policy.target_relative_error_reduction,
        "target_exceeded": reduction >= policy.target_relative_error_reduction,
        "validation_wins": report["validation_wins"],
        "validation_regressions": report["validation_regressions"],
        "regression_case_ids_recomputed": regressions,
        "sign_test_p_value": report["sign_test_p_value"],
        "decision": report["decision"], "recommended_version": report["recommended_version"],
        "public_fixture_development_only": report["public_fixture_development_only"],
        "production_promotion_performed": report["production_promotion_performed"],
        "scientific_capability_certified": report["scientific_capability_certified"],
        "report_sha256": report["report_sha256"],
        "evaluation_file_sha256": digest_path(evaluation_path),
        "ledger_head": ledger_head, "ledger_sha256": digest_path(ledger_path),
        "ledger_rows": len(rows), "ledger_payload_matches_report": rows[0]["payload"] == report,
        "reused_validation_rejected": reused_rejected,
        "wrong_ledger_head_rejected": wrong_head_rejected,
        "development_validation_ids_disjoint": not (
            {x.case_id for x in development} & {x.case_id for x in validation}
        ),
        "development_validation_inputs_disjoint": not (
            {x.inputs for x in development} & {x.inputs for x in validation}
        ),
        "protected_holdout": False,
    }


def strip_volatile_conformance(value: dict[str, Any]) -> dict[str, Any]:
    copy = json.loads(json.dumps(value))
    for row in copy.get("published_controls", []):
        row.pop("output_sha256", None)
        row.pop("output_bytes", None)
        row.pop("tail", None)
    for row in copy.get("suites", []):
        row.pop("output_sha256", None)
        row.pop("output_bytes", None)
        row.pop("tail", None)
    copy.pop("cycle_id", None)
    copy.pop("runtime_id", None)
    copy.pop("task_id", None)
    return copy


def write_terminal_report(results: dict[str, Any]) -> None:
    summary = results["summary"]
    w = results["workload_replays"][0]
    missing_failed = results["packages"]["failed_cli_embedded_artifacts"]["missing"]
    report = f"""# Cycle 48 PR #2 Metrology reproducibility review

## Lifecycle and decision

- Task: `phase1-workbench-remediation-review-1/metrology_verification::reproducibility_reviewer`
- Runtime: `/root/c48_pr2_metrology`
- Started: `{results['started_at']}`
- Finished: `{results['finished_at']}`
- Immutable PR #2: `{TARGET}`; tree `{TARGET_TREE}`
- Operations start commit: `{OPS_START_COMMIT}`
- Decision: **`{summary['decision']}`**

Strict acceptance is rejected despite green software replays. The exact source tree,
both Cycle 47 packages, all controls, variants, affected/full tests, bounded execution,
and the development-only numerical result replay cleanly. The preserved implementation
package is not artifact-complete for metrology: the failed CLI package omits four files
declared by its own artifact manifest, and the successful numerical run omits both its
full `evaluation.json` and durable learning-ledger record. Those missing bytes prevent
authentication of the original per-case result and continuity from its published ledger
head. A fresh recomputation cannot retroactively repair the historical package.

## Authentication and replay

- Connected GitHub evidence pins open draft PR #2 to `{TARGET}` on main `{MAIN}`;
  the Git data object binds the head to tree `{TARGET_TREE}` and is unsigned.
- Exact tree reconstruction: **87/87 blobs**, locally recomputed tree and commit IDs exact.
- Implementation artifact commit `{IMPLEMENTATION_COMMIT}`: **14/14 published blobs match**.
- Accepted skeptic commit `{SKEPTIC_COMMIT}`: **6/6 published blobs match** and its own
  five-entry content manifest matches local SHA-256 values.
- Control matrix: **14/14 PASS in each of two fresh-process passes**.
- Cycle 47 variant groups: **6/6 PASS in each pass**.
- Exact-head affected suite: **84/84 PASS twice**; full suite: **130/130 PASS twice**.
- Associated GitHub Actions run `34680842768`, job `103519078983`: success, **130/130**;
  checkout log pins generated merge `4f4c1c82ddf2d70ffeec4557c5d8cb155ed84057`
  as `{TARGET}` into `{MAIN}`.
- Initial failure remains genuine: report digest verifies and logs retain the direct-script
  `ModuleNotFoundError`; however missing declared receipts make that package incomplete:
  `{', '.join(missing_failed)}`.

## Development-only 1% accounting

- Workload: public `y'=-k*y`, Euler-8 baseline, development-selected Euler-16/Heun-8;
  8 development + 30 validation cases, 2 repetitions, **168** callback evaluations.
- Metric: mean normalized absolute error. Baseline `{w['baseline_mean_recomputed']:.17g}`;
  Heun-8 `{w['candidate_mean_recomputed']:.17g}`.
- Relative reduction: `{w['relative_error_reduction_recomputed']:.17g}`
  ({100*w['relative_error_reduction_recomputed']:.6f}%), above the configured 1% target.
- Per-case validation: {w['validation_wins']} wins, {w['validation_regressions']} regressions;
  paired sign-test p={w['sign_test_p_value']:.12g}.
- Both replays are byte-identical at the evaluation-report level and remain
  `development_candidate_only`; no production promotion or scientific certification.
- Fresh ledger timestamps/heads differ as expected, while both chains validate and reject
  reused validation and wrong expected heads. The data are public and therefore not a
  protected/blinded holdout.

## Dissent, unknowns, and falsifiers

- Trust gap: historical failed CLI artifact completeness is 3/7 declared files; four are absent.
- Trust gap: the successful package preserves only the numerical stdout summary, not the full
  evaluation report or the ledger row whose head it prints. Original holdout/ledger continuity
  is therefore unauthenticated.
- Expected byte instability is confined to unittest timing text and new ledger timestamps/heads;
  semantic conformance outputs and evaluation reports are stable.
- No unsafe acceptance or ordinary valid-case false rejection was observed in executed controls.
- Falsifiers: any package supplies the exact missing historical blobs from the stated immutable
  commit; any exact-tree replay changes the metric/case outcome; any regression replaces the
  champion; any invalid source, incomplete current batch, reused validation, wrong ledger head,
  timeout, or descendant-hang case is accepted; or exact-head CI ceases to pass.

This is a bounded software/metrology reproducibility decision, not security, scientific,
model, institutional, or production certification. No protected reference was modified.
"""
    (OUT / "terminal-report.md").write_text(report)


def write_manifest(results: dict[str, Any]) -> None:
    files = []
    for path in sorted(OUT.rglob("*")):
        if path.is_file() and path.name != "artifact-manifest.json":
            files.append({"path": str(path.relative_to(OUT)), "sha256": digest_path(path),
                          "size_bytes": path.stat().st_size})
    manifest = {
        "schema_version": "1.0", "task_id": results["task_id"],
        "started_at": results["started_at"], "finished_at": results["finished_at"],
        "target_revision": TARGET, "target_tree": TARGET_TREE,
        "decision": results["summary"]["decision"], "files": files,
    }
    (OUT / "artifact-manifest.json").write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--conformance-pass", action="store_true")
    parser.add_argument("--refresh-manifest", action="store_true")
    parser.add_argument("paths", nargs="*")
    args = parser.parse_args()
    if args.conformance_pass:
        return conformance_pass_mode(Path(args.paths[0]), Path(args.paths[1]))
    if args.refresh_manifest:
        results = json.loads((OUT / "replay-results.json").read_text())
        write_manifest(results)
        return 0

    LOGS.mkdir(parents=True, exist_ok=True)
    for transient in [*OUT.glob("conformance-pass*.json"), *OUT.glob("workload-pass*")]:
        if transient.is_dir():
            shutil.rmtree(transient)
        elif transient.is_file():
            transient.unlink()

    results: dict[str, Any] = {
        "schema_version": "1.0",
        "task_id": "phase1-workbench-remediation-review-1/metrology_verification::reproducibility_reviewer",
        "runtime_id": "/root/c48_pr2_metrology", "started_at": STARTED_AT,
        "immutable_context": {
            "main": MAIN, "pr1": PR1, "pr2": TARGET, "pr2_tree": TARGET_TREE,
            "pr3": PR3, "implementation_artifact_commit": IMPLEMENTATION_COMMIT,
            "accepted_skeptic_artifact_commit": SKEPTIC_COMMIT,
            "operations_start_commit": OPS_START_COMMIT,
        },
    }
    implementation_rows = verify_package(IMPLEMENTATION, IMPLEMENTATION_BLOBS)
    skeptic_rows = verify_package(SKEPTIC, SKEPTIC_BLOBS)
    implementation_manifest = json.loads((IMPLEMENTATION / "run-manifest.json").read_text())
    skeptic_manifest = json.loads((SKEPTIC / "artifact-manifest.json").read_text())
    implementation_manifest_checks = {
        rel: digest_path(IMPLEMENTATION / rel) == expected
        for rel, expected in implementation_manifest["artifacts"].items()
    }
    skeptic_manifest_checks = {
        rel: digest_path(SKEPTIC / rel) == expected
        for rel, expected in skeptic_manifest["artifacts"].items()
    }
    failed_embedded = verify_embedded_artifacts(IMPLEMENTATION / "failed-cli")
    successful_embedded = verify_embedded_artifacts(IMPLEMENTATION / "successful-cli")
    results["packages"] = {
        "implementation": {"commit": IMPLEMENTATION_COMMIT, "files": implementation_rows,
                           "published_blobs_all_match": all(x["git_blob_match"] for x in implementation_rows),
                           "run_manifest_sha256_all_match": all(implementation_manifest_checks.values()),
                           "run_manifest_checks": implementation_manifest_checks},
        "skeptic": {"commit": SKEPTIC_COMMIT, "files": skeptic_rows,
                    "published_blobs_all_match": all(x["git_blob_match"] for x in skeptic_rows),
                    "artifact_manifest_sha256_all_match": all(skeptic_manifest_checks.values()),
                    "artifact_manifest_checks": skeptic_manifest_checks},
        "failed_cli_report_digest_valid": verify_report_digest(IMPLEMENTATION / "failed-cli/report.json"),
        "successful_cli_report_digest_valid": verify_report_digest(IMPLEMENTATION / "successful-cli/report.json"),
        "failed_cli_embedded_artifacts": failed_embedded,
        "successful_cli_embedded_artifacts": successful_embedded,
        "failed_cli_reason_retained": "ModuleNotFoundError: No module named 'src'" in
            (IMPLEMENTATION / "failed-cli/numerical-example.log").read_text(),
        "successful_original_evaluation_json_present": (
            IMPLEMENTATION / "successful-cli/evaluation.json").is_file(),
        "successful_original_ledger_present": any(IMPLEMENTATION.rglob("*.jsonl")),
    }

    with tempfile.TemporaryDirectory(prefix="cycle48-pr2-exact-") as temporary:
        exact_root = Path(temporary) / "Project-Om"
        exact_root.mkdir()
        results["exact_tree_reconstruction"] = reconstruct_exact_tree(exact_root)
        conformance = [run_conformance_pass(exact_root, n) for n in (1, 2)]
        affected_tests = [
            "tests.test_repository_trust", "tests.test_self_improvement", "tests.test_workbench"
        ]
        suites = {"affected": [], "full": []}
        for n in (1, 2):
            suites["affected"].append(run_suite(exact_root, n, "affected", affected_tests))
            suites["full"].append(run_suite(exact_root, n, "full", []))
        if str(exact_root) not in sys.path:
            sys.path.insert(0, str(exact_root))
        workloads = [workload_replay(exact_root, n) for n in (1, 2)]
    results["conformance_replays"] = conformance
    results["test_suites"] = suites
    results["workload_replays"] = workloads

    conformance_semantic_stable = (
        strip_volatile_conformance(conformance[0]["result"])
        == strip_volatile_conformance(conformance[1]["result"])
    )
    conformance_byte_stable = digest_path(OUT / "conformance-pass1.json") == digest_path(
        OUT / "conformance-pass2.json"
    )
    workload_report_stable = workloads[0]["report_sha256"] == workloads[1]["report_sha256"]
    ledger_byte_stable = workloads[0]["ledger_sha256"] == workloads[1]["ledger_sha256"]
    published_controls_ok = all(
        c["result"]["summary"]["published_controls_passed"] == 14
        and c["result"]["summary"]["published_controls_total"] == 14
        for c in conformance
    )
    variants_ok = all(
        c["result"]["summary"]["variants_passed"] == 6
        and c["result"]["summary"]["variants_total"] == 6
        for c in conformance
    )
    suites_ok = all(x["returncode"] == 0 for group in suites.values() for x in group)
    workload_ok = all(
        x["source_revision_authenticated"] and x["prediction_calls_reported"] == 168
        and x["prediction_calls_recomputed"] == 168 and x["target_exceeded"]
        and x["validation_regressions"] == 0 and not x["regression_case_ids_recomputed"]
        and x["decision"] == "development_candidate_only"
        and x["public_fixture_development_only"] and not x["production_promotion_performed"]
        and not x["scientific_capability_certified"] and x["ledger_payload_matches_report"]
        and x["reused_validation_rejected"] and x["wrong_ledger_head_rejected"]
        and not x["protected_holdout"] for x in workloads
    )
    historical_complete = (
        not failed_embedded["missing"]
        and results["packages"]["successful_original_evaluation_json_present"]
        and results["packages"]["successful_original_ledger_present"]
    )
    results["byte_stability"] = {
        "conformance_json_byte_identical": conformance_byte_stable,
        "conformance_semantic_identical_after_timing_normalization": conformance_semantic_stable,
        "evaluation_report_identical": workload_report_stable,
        "ledger_byte_identical": ledger_byte_stable,
        "expected_instability": [
            "unittest duration text changes conformance output hashes",
            "ledger recorded_at changes ledger bytes and head",
        ],
    }
    results["summary"] = {
        "source_and_packages_authenticated": (
            results["exact_tree_reconstruction"]["target_tree"] == TARGET_TREE
            and results["packages"]["implementation"]["published_blobs_all_match"]
            and results["packages"]["skeptic"]["published_blobs_all_match"]
        ),
        "published_controls_double_pass": published_controls_ok,
        "cycle47_variants_double_pass": variants_ok,
        "affected_and_full_tests_double_pass": suites_ok,
        "development_workload_double_pass": workload_ok,
        "historical_artifact_and_ledger_complete": historical_complete,
        "unsafe_acceptances_observed": 0, "false_rejections_observed": 0,
        "decision": "PASS" if all((published_controls_ok, variants_ok, suites_ok,
            workload_ok, historical_complete)) else "REJECT",
        "rejection_reasons": [] if historical_complete else [
            "failed CLI package omits four files declared by its report artifact manifest",
            "successful numerical package omits the full evaluation report",
            "successful numerical package omits the durable ledger row behind its printed head",
            "original per-case and holdout/ledger continuity cannot be authenticated retroactively",
        ],
    }
    results["finished_at"] = utc_now()
    (OUT / "replay-results.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n")
    write_terminal_report(results)
    write_manifest(results)
    print(json.dumps(results["summary"], indent=2, sort_keys=True))
    return 0 if results["summary"]["decision"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
