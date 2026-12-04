#!/usr/bin/env python3
"""Cycle 49 PR #2 remediation-3 benign read-only conformance replay.

All transient writes are confined to this review directory.  The script rebuilds
the authenticated target tree, executes inspected repository tests/fixtures, and
performs benign evidence-package mutations.  It is not a security sandbox or a
scientific benchmark.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha1, sha256
import importlib.util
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
REMEDIATION = WORKSPACE / "cycle48/pr2_remediation3/repo"
OLD_EXACT = WORKSPACE / "cycle47/pr2_review2/snapshot"
MAIN_POOL = WORKSPACE / "Project-Om"
BASE_TREE_MANIFEST = WORKSPACE / "cycle48/pr2_metrology/target-tree.json"
BASE_SOURCE_BLOBS = WORKSPACE / "cycle48/pr2_metrology/source-blobs"
OLD_PACKAGES = WORKSPACE / "cycle47/pr2_remediation2/artifacts"
CONFORMANCE = OUT / "conformance_review.py"
GITHUB_AUTH = OUT / "github-authentication.json"
LOGS = OUT / "logs"
WORK = OUT / "_work"

TARGET = "dbe204a81e294fb41a68ef8295350970e5a34e38"
TARGET_TREE = "5851c2ccdc80253f58dae011f5c6f1296bb14c83"
TARGET_PARENT = "620f0ae85f300702da2717efdfebe6fcfb7713f4"
MAIN = "9a6265a503dcaf2e56298927355859e9e8aa6b9c"
OLD_REJECTION_ARTIFACTS = "613515bfffa12ed4cd37b253c47a0212d9ae6225"
REMEDIATION_ARTIFACTS = "d1f6f05c06359f5051168589cf1f494b4f4c305e"
FILTER_FAILURE_ARTIFACTS = "20072241c4572061377092f0f22b47edde5c1217"
STARTED_AT = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

CHANGED_BLOBS = {
    "examples/run_workbench.py": "220fc68881c4dc214acdce974d1da8767f2ee24c",
    "examples/self_improvement_cycle.py": "fdbb5d78bbc12c42b219e821cdcc2e3c48bac7d8",
    "research/operations/evaluation-authority.json": "2bcb24851b10dcda1a00bc1a00a5d8ea7c5ac0ac",
    "skills/workbench/SKILL.md": "793dd280bcb8c3d34155fb0c36629f004a9d9e0a",
    "src/council/repository_trust.py": "01e7c248c976065fbc5ea3e3f32b7ae66cd1b409",
    "src/council/self_improvement.py": "7ffb6ebc451c5eac398257c42bfc86ef3506f1ec",
    "src/council/workbench.py": "8d582c3c992ae1f9e6bad376b627d0a172d82a0f",
    "tests/test_self_improvement.py": "7551a0bdce7790b5f3d1280aa347446507179068",
    "tests/test_workbench.py": "d37526685e0515299f4ceed9f80e4954b6ceb53c",
}

OLD_PACKAGE_BLOBS = {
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


def now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def blob(path: Path) -> str:
    return subprocess.check_output(
        ["git", "hash-object", "--no-filters", str(path)], text=True
    ).strip()


def identity(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    return {"sha256": sha256(data).hexdigest(), "size_bytes": len(data)}


def canonical_hash(value: dict[str, Any]) -> str:
    data = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return sha256(data).hexdigest()


def run(argv: list[str], cwd: Path, log_name: str, timeout: float = 240) -> dict[str, Any]:
    started = now()
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONHASHSEED": "0"}
    done = subprocess.run(
        argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, text=True, timeout=timeout, check=False,
    )
    path = LOGS / log_name
    path.write_text(done.stdout)
    return {
        "argv": argv, "started_at": started, "finished_at": now(),
        "returncode": done.returncode, "log": str(path.relative_to(OUT)),
        "output_sha256": sha256(done.stdout.encode()).hexdigest(),
        "output_bytes": len(done.stdout.encode()),
    }


def commit_bytes(tree: str) -> tuple[str, bytes, str]:
    stamp = int(datetime.fromisoformat("2026-09-12T08:37:10+00:00").timestamp())
    who = "Rahul Dev Verseya <74716369+dev091@users.noreply.github.com>"
    message = "Make workbench evidence packages atomic and complete"
    for minutes in range(-12 * 60, 14 * 60 + 1):
        sign = "+" if minutes >= 0 else "-"
        absolute = abs(minutes)
        zone = f"{sign}{absolute // 60:02d}{absolute % 60:02d}"
        for suffix in ("", "\n", "\n\n"):
            raw = (
                f"tree {tree}\nparent {TARGET_PARENT}\nauthor {who} {stamp} {zone}\n"
                f"committer {who} {stamp} {zone}\n\n{message}{suffix}"
            ).encode()
            oid = sha1(f"commit {len(raw)}\0".encode() + raw).hexdigest()
            if oid == TARGET:
                return oid, raw, zone
    raise RuntimeError("could not reproduce authenticated target commit object")


def reconstruct(root: Path) -> dict[str, Any]:
    old = json.loads(BASE_TREE_MANIFEST.read_text())
    rows = []
    for item in old["tree"]:
        if item["type"] != "blob":
            continue
        rel = item["path"]
        expected = CHANGED_BLOBS.get(rel, item["sha"])
        pools = (REMEDIATION / rel, OLD_EXACT / rel, MAIN_POOL / rel, BASE_SOURCE_BLOBS / expected)
        source = next((p for p in pools if p.is_file() and blob(p) == expected), None)
        if source is None:
            raise RuntimeError(f"missing exact blob {expected} for {rel}")
        dest = root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
        dest.chmod(0o644)
        rows.append({"path": rel, "git_blob_sha": expected, "source": str(source.relative_to(WORKSPACE))})
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    tree = subprocess.check_output(["git", "write-tree"], cwd=root, text=True).strip()
    if tree != TARGET_TREE:
        raise RuntimeError(f"target tree mismatch: {tree}")
    oid, raw, zone = commit_bytes(tree)
    written = subprocess.run(
        ["git", "hash-object", "-t", "commit", "-w", "--stdin"], cwd=root,
        input=raw, stdout=subprocess.PIPE, check=True,
    ).stdout.decode().strip()
    if written != oid:
        raise RuntimeError("target commit write mismatch")
    subprocess.run(["git", "symbolic-ref", "HEAD", "refs/heads/review"], cwd=root, check=True)
    subprocess.run(["git", "update-ref", "refs/heads/review", TARGET], cwd=root, check=True)
    return {"commit": oid, "tree": tree, "parent": TARGET_PARENT, "timezone": zone,
            "blob_count": len(rows), "changed_blob_matches": len(CHANGED_BLOBS)}


def old_contradictions() -> dict[str, Any]:
    blob_checks = []
    for rel, expected in OLD_PACKAGE_BLOBS.items():
        path = OLD_PACKAGES / rel
        observed = blob(path) if path.is_file() else None
        blob_checks.append({"path": rel, "expected_blob": expected, "observed_blob": observed,
                            "match": observed == expected})
    failed_dir = OLD_PACKAGES / "failed-cli"
    failed = json.loads((failed_dir / "report.json").read_text())
    declared = set(failed["artifact_manifest"])
    present = {name for name in declared if (failed_dir / name).is_file()}
    success_dir = OLD_PACKAGES / "successful-cli"
    success_log = (success_dir / "numerical-example.log").read_text()
    summary = json.loads(success_log)
    return {
        "authenticated_blob_matches": sum(x["match"] for x in blob_checks),
        "authenticated_blob_total": len(blob_checks), "blob_checks": blob_checks,
        "CON-WB-C48-001": {
            "declared": sorted(declared), "present": sorted(present),
            "missing": sorted(declared - present), "complete": declared == present,
            "failure_reason_retained": "ModuleNotFoundError" in (
                (failed_dir / "improvement-tests.log").read_text()
                + (failed_dir / "numerical-example.log").read_text()),
        },
        "CON-WB-C48-002": {
            "evaluation_present": (success_dir / "numerical/evaluation.json").is_file(),
            "ledger_present": any(success_dir.glob("*.jsonl")),
            "printed_ledger_head": summary.get("ledger_head"),
        },
    }


def conformance_pass(root: Path, number: int) -> dict[str, Any]:
    result_path = OUT / f"conformance-pass{number}.json"
    spec = importlib.util.spec_from_file_location(f"cycle47_conformance_{number}", CONFORMANCE)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load prior conformance review")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.ROOT = root
    module.IMPLEMENTATION_DIR = OLD_PACKAGES
    module.RESULT = result_path
    started = now()
    old_out, old_err = sys.stdout, sys.stderr
    from io import StringIO
    capture = StringIO()
    try:
        sys.stdout = capture
        sys.stderr = capture
        returncode = int(module.main())
    finally:
        sys.stdout, sys.stderr = old_out, old_err
        (LOGS / f"conformance-pass{number}.log").write_text(capture.getvalue())
    value = json.loads(result_path.read_text())
    return {"started_at": started, "finished_at": now(), "returncode": returncode,
            "log": f"logs/conformance-pass{number}.log", "summary": value["summary"]}


def semantic_continuity(package: Path) -> dict[str, Any]:
    report = json.loads((package / "report.json").read_text())
    evaluation = json.loads((package / "numerical/evaluation.json").read_text())
    row = json.loads((package / "numerical/ledger-entry.json").read_text())
    head = json.loads((package / "numerical/ledger-head.json").read_text())
    ledger = (package / "development-learning-ledger.jsonl").read_bytes()
    entry = (package / "numerical/ledger-entry.json").read_bytes()
    comparisons = {
        "ledger_bytes_equal_entry_bytes": ledger == entry,
        "row_payload_equals_evaluation": row["payload"] == evaluation,
        "row_hash_equals_head": row["entry_sha256"] == head["ledger_head"],
        "report_evaluation_run_id": report["run_id"] == evaluation["run_id"],
        "report_head_run_id": report["run_id"] == head["run_id"],
        "source_revision": evaluation["source_revision"] == TARGET,
        "authority_source_revision": evaluation["repository_authority"]["source_revision"] == TARGET,
        "candidate_identity": head["recommended_identity_sha256"] == evaluation["candidate_validation"]["identity_sha256"],
        "baseline_identity": head["baseline_identity_sha256"] == evaluation["baseline_development"]["identity_sha256"],
        "development_digest": head["development_digest"] == evaluation["development_digest"],
        "validation_digest": head["validation_digest"] == evaluation["validation_digest"],
        "authority_id": head["authority_id"] == evaluation["repository_authority"]["authority_id"],
        "manifest_blob": head["manifest_git_blob_sha"] == evaluation["repository_authority"]["manifest_git_blob_sha"],
        "evaluation_report_hash": head["evaluation_report_sha256"] == evaluation["report_sha256"],
    }
    return {"comparisons": comparisons, "passed": sum(comparisons.values()),
            "total": len(comparisons), "all_match": all(comparisons.values()),
            "artifact_count": len(report["artifact_manifest"]),
            "decision": evaluation["decision"], "production_promotion_performed": evaluation["production_promotion_performed"],
            "scientific_capability_certified": evaluation["scientific_capability_certified"],
            "prediction_calls": evaluation["prediction_calls"],
            "relative_error_reduction": evaluation["relative_error_reduction"],
            "validation_wins": evaluation["validation_wins"],
            "validation_regressions": evaluation["validation_regressions"],
    }


def rebind_package(package: Path, mutate) -> None:
    """Apply a nested-artifact mutation and consistently rebind package hashes."""
    report_path = package / "report.json"
    report = json.loads(report_path.read_text())
    mutate(package)
    numeric = next(x for x in report["tasks"] if x["task_id"] == "numerical-example")
    for name in numeric["artifact_paths"]:
        ident = identity(package / name)
        numeric["artifacts"][name] = ident
        report["artifact_manifest"][name] = ident
    receipt = package / "numerical-example.json"
    receipt.write_text(json.dumps(numeric, indent=2, sort_keys=True) + "\n")
    report["artifact_manifest"]["numerical-example.json"] = identity(receipt)
    checkpoint_path = package / "checkpoint.json"
    checkpoint = json.loads(checkpoint_path.read_text())
    checkpoint["tasks"] = report["tasks"]
    checkpoint_path.write_text(json.dumps(checkpoint, indent=2, sort_keys=True) + "\n")
    report["artifact_manifest"]["checkpoint.json"] = identity(checkpoint_path)
    unsigned = dict(report)
    unsigned.pop("report_sha256", None)
    report["report_sha256"] = canonical_hash(unsigned)
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


def attacks(root: Path, fresh: Path) -> dict[str, Any]:
    sys.path.insert(0, str(root))
    from src.council.repository_trust import load_repository_authority
    from src.council.workbench import WorkLimits, WorkTask, run_batch, verify_batch_report
    authority = load_repository_authority(root, revision=TARGET)
    rows: list[dict[str, Any]] = []

    def add(case: str, expected: str, observed_accept: bool, detail: str) -> None:
        unsafe = observed_accept if expected == "reject" else not observed_accept
        rows.append({"case": case, "expected": expected, "observed": "accept" if observed_accept else "reject",
                     "unsafe_accept": expected == "reject" and observed_accept,
                     "false_reject": expected == "accept" and not observed_accept,
                     "result": "FAIL" if unsafe else "PASS", "detail": detail})

    valid = json.loads((fresh / "report.json").read_text())
    add("VALID-COMPLETE", "accept", verify_batch_report(valid, fresh, authority), "unaltered complete package")

    direct = WORK / "failed-direct"
    tasks = [
        WorkTask("a", (sys.executable, "examples/verified_task.py", "compile"), source_path="examples/verified_task.py"),
        WorkTask("b", (sys.executable, "examples/verified_task.py", "invalid-mode"), source_path="examples/verified_task.py"),
        WorkTask("c", (sys.executable, "examples/verified_task.py", "compile"), source_path="examples/verified_task.py"),
    ]
    failed_report = run_batch(tasks, root=root, output_dir=direct, authority=authority,
                              limits=WorkLimits(parallel_commands=1, task_timeout_seconds=3, batch_timeout_seconds=12))
    add("VALID-FAILED-COMPLETE", "accept", verify_batch_report(failed_report, direct, authority),
        f"failed run retained {len(failed_report['artifact_manifest'])} direct artifacts")
    for name in sorted(failed_report["artifact_manifest"]):
        trial = WORK / ("omit-direct-" + name.replace(".", "_"))
        shutil.copytree(direct, trial)
        (trial / name).unlink()
        add("OMIT-DIRECT-" + name, "reject", verify_batch_report(failed_report, trial, authority),
            "one declared failed-run artifact removed")

    for name in ("numerical/evaluation.json", "development-learning-ledger.jsonl",
                 "numerical/ledger-entry.json", "numerical/ledger-head.json"):
        trial = WORK / ("omit-nested-" + name.replace("/", "-").replace(".", "_"))
        shutil.copytree(fresh, trial)
        (trial / name).unlink()
        add("OMIT-NESTED-" + name, "reject", verify_batch_report(valid, trial, authority),
            "one declared successful nested artifact removed")

    trial = WORK / "naive-hash-rewrite"
    shutil.copytree(fresh, trial)
    (trial / "numerical/evaluation.json").write_bytes((trial / "numerical/evaluation.json").read_bytes() + b" ")
    add("NAIVE-HASH-SIZE-REWRITE", "reject", verify_batch_report(valid, trial, authority),
        "artifact bytes changed without receipt/manifest rebinding")

    mismatch_mutations = {
        "RUN-ID": lambda p: _edit_json(p / "numerical/evaluation.json", lambda x: x.__setitem__("run_id", "forged-run-id")),
        "CANDIDATE-ID": lambda p: _edit_json(p / "numerical/evaluation.json", lambda x: x["candidate_validation"].__setitem__("identity_sha256", "f" * 64)),
        "WORKLOAD-ID": lambda p: _edit_json(p / "numerical/evaluation.json", lambda x: x.__setitem__("validation_digest", "e" * 64)),
        "AUTHORITY-ID": lambda p: _edit_json(p / "numerical/evaluation.json", lambda x: x["repository_authority"].__setitem__("authority_id", "forged-authority")),
        "LEDGER-BYTES": lambda p: (p / "development-learning-ledger.jsonl").write_bytes((p / "development-learning-ledger.jsonl").read_bytes() + b"\n"),
        "LEDGER-HEAD": lambda p: _edit_json(p / "numerical/ledger-head.json", lambda x: x.__setitem__("ledger_head", "d" * 64)),
    }
    for label, mutation in mismatch_mutations.items():
        trial = WORK / ("coherent-rebind-" + label.lower())
        shutil.copytree(fresh, trial)
        rebind_package(trial, mutation)
        rebound = json.loads((trial / "report.json").read_text())
        add("COHERENT-REBIND-" + label, "reject", verify_batch_report(rebound, trial, authority),
            "nested semantic identity changed and all package SHA-256/size receipts consistently rebound")

    existing = WORK / "existing-final"
    existing.mkdir(); (existing / "sentinel").write_text("immutable")
    rejected = False
    try:
        run_batch([tasks[0]], root=root, output_dir=existing, authority=authority)
    except FileExistsError:
        rejected = True
    add("FINAL-OVERWRITE", "reject", not rejected,
        f"FileExistsError={rejected};sentinel={(existing / 'sentinel').read_text()}")

    for label, paths in (("TRAVERSAL", ("../outside",)), ("ABSOLUTE", ("/outside",)),
                         ("DUPLICATE", ("same", "same"))):
        rejected = False
        try:
            WorkTask("x", (sys.executable, "examples/verified_task.py", "compile"),
                     source_path="examples/verified_task.py", artifact_paths=paths)
        except ValueError:
            rejected = True
        add("ARTIFACT-" + label, "reject", not rejected, f"constructor rejected={rejected}")
    collision_rejected = False
    try:
        run_batch([
            WorkTask("x", (sys.executable, "examples/verified_task.py", "compile"), source_path="examples/verified_task.py", artifact_paths=("same",)),
            WorkTask("y", (sys.executable, "examples/verified_task.py", "compile"), source_path="examples/verified_task.py", artifact_paths=("same/file",)),
        ], root=root, output_dir=WORK / "collision-final", authority=authority)
    except ValueError:
        collision_rejected = True
    add("ARTIFACT-COLLISION", "reject", not collision_rejected, f"pre-execution rejected={collision_rejected}")
    return {"cases": rows, "passed": sum(x["result"] == "PASS" for x in rows), "total": len(rows),
            "unsafe_accepts": sum(x["unsafe_accept"] for x in rows),
            "false_rejects": sum(x["false_reject"] for x in rows)}


def _edit_json(path: Path, edit) -> None:
    value = json.loads(path.read_text())
    edit(value)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def main() -> int:
    LOGS.mkdir(parents=True, exist_ok=True)
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir()
    exact = WORK / "exact-target"
    exact.mkdir()
    authentication = reconstruct(exact)
    old = old_contradictions()
    passes = [conformance_pass(exact, 1), conformance_pass(exact, 2)]
    affected = run([sys.executable, "-m", "unittest", "-v", "tests.test_repository_trust",
                    "tests.test_self_improvement", "tests.test_workbench"], exact, "affected.log")
    full = run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], exact, "full.log")
    fresh = WORK / "fresh-package"
    cli = run([sys.executable, "-m", "examples.run_workbench", "--output", str(fresh),
               "--source-revision", TARGET], exact, "fresh-cli.log")
    continuity = semantic_continuity(fresh) if cli["returncode"] == 0 else {"all_match": False}
    adversarial = attacks(exact, fresh) if cli["returncode"] == 0 else {"unsafe_accepts": 1, "false_rejects": 0}
    controls_ok = all(
        p["returncode"] == 0 and p["summary"]["published_controls_passed"] == 14
        and p["summary"]["variants_passed"] == 6 for p in passes
    )
    safe = adversarial["unsafe_accepts"] == 0 and adversarial["false_rejects"] == 0
    decision = "PASS" if all((authentication["commit"] == TARGET, controls_ok,
        affected["returncode"] == 0, full["returncode"] == 0, cli["returncode"] == 0,
        continuity.get("all_match"), safe)) else "REJECT"
    result = {
        "schema_version": "1.0", "task_id": "phase1-workbench-remediation-3-review-recovery-1/ai_for_science::skeptic_red_team",
        "started_at": STARTED_AT, "finished_at": now(), "decision": decision,
        "target": {"repository": "dev091/Project-Om", "head": TARGET, "tree": TARGET_TREE,
                   "parent": TARGET_PARENT, "main": MAIN},
        "artifact_commits": {"old_rejection": OLD_REJECTION_ARTIFACTS,
                             "remediation3": REMEDIATION_ARTIFACTS,
                             "preserved_filter_failure": FILTER_FAILURE_ARTIFACTS},
        "github_authentication": json.loads(GITHUB_AUTH.read_text()),
        "exact_reconstruction": authentication, "old_contradictions": old,
        "prior_controls": {"passes": passes, "double_pass": controls_ok},
        "tests": {"affected": affected, "full": full, "fresh_cli": cli},
        "positive_continuity": continuity, "adversarial": adversarial,
        "associated_ci": {"run_id": 34683742212, "job_id": 103526942000,
                          "conclusion": "success", "tests": "138/138", "generated_merge": "2b0867328adf0298912d259ba6358f769b0a0cec"},
        "boundaries": {"development_only": True, "production_promotion": False,
                       "security_certification": False, "scientific_certification": False,
                       "model_certification": False, "institutional_certification": False,
                       "physical_execution": False},
    }
    (OUT / "challenge-results.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"decision": decision, "unsafe_accepts": adversarial["unsafe_accepts"],
                      "false_rejects": adversarial["false_rejects"], "controls_ok": controls_ok,
                      "affected_rc": affected["returncode"], "full_rc": full["returncode"]}, sort_keys=True))
    return 0 if decision == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
