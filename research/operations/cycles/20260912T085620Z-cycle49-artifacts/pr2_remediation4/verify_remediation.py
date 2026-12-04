#!/usr/bin/env python3
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

OUT = Path(__file__).resolve().parent
ROOT = OUT / "repo"
TARGET = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()


def identity(path: Path) -> dict[str, object]:
    data = path.read_bytes()
    return {"sha256": sha256(data).hexdigest(), "size_bytes": len(data)}


def edit(path: Path, change) -> None:
    value = json.loads(path.read_text())
    change(value)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def rebind(package: Path, mutate) -> dict:
    report_path = package / "report.json"
    report = json.loads(report_path.read_text())
    mutate(package)
    task = next(x for x in report["tasks"] if x["task_id"] == "numerical-example")
    for name in task["artifact_paths"]:
        item = identity(package / name)
        task["artifacts"][name] = item
        report["artifact_manifest"][name] = item
    receipt = package / "numerical-example.json"
    receipt.write_text(json.dumps(task, indent=2, sort_keys=True) + "\n")
    report["artifact_manifest"]["numerical-example.json"] = identity(receipt)
    checkpoint_path = package / "checkpoint.json"
    checkpoint = json.loads(checkpoint_path.read_text())
    checkpoint["tasks"] = report["tasks"]
    checkpoint_path.write_text(json.dumps(checkpoint, indent=2, sort_keys=True) + "\n")
    report["artifact_manifest"]["checkpoint.json"] = identity(checkpoint_path)
    unsigned = dict(report)
    unsigned.pop("report_sha256", None)
    report["report_sha256"] = sha256(json.dumps(
        unsigned, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()).hexdigest()
    report_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return report


def main() -> int:
    sys.path.insert(0, str(ROOT))
    from src.council.repository_trust import load_repository_authority
    from src.council.workbench import verify_batch_report

    authority = load_repository_authority(ROOT, revision=TARGET)
    with tempfile.TemporaryDirectory(dir=OUT) as temporary:
        fresh = Path(temporary) / "fresh"
        cli = subprocess.run(
            [sys.executable, "-m", "examples.run_workbench", "--output", str(fresh),
             "--source-revision", TARGET], cwd=ROOT, text=True,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False,
        )
        valid_report = json.loads((fresh / "report.json").read_text())
        valid = verify_batch_report(valid_report, fresh, authority)
        mutations = {
            "run_id": lambda p: edit(p / "numerical/evaluation.json", lambda x: x.__setitem__("run_id", "different-run")),
            "candidate_identity": lambda p: edit(p / "numerical/evaluation.json", lambda x: x["candidate_validation"].__setitem__("identity_sha256", "f" * 64)),
            "validation_digest": lambda p: edit(p / "numerical/evaluation.json", lambda x: x.__setitem__("validation_digest", "e" * 64)),
            "authority_identity": lambda p: edit(p / "numerical/evaluation.json", lambda x: x["repository_authority"].__setitem__("authority_id", "different-authority")),
            "ledger_bytes": lambda p: (p / "development-learning-ledger.jsonl").write_bytes((p / "development-learning-ledger.jsonl").read_bytes() + b"\n"),
            "ledger_head": lambda p: edit(p / "numerical/ledger-head.json", lambda x: x.__setitem__("ledger_head", "d" * 64)),
        }
        rows = []
        for name, mutation in mutations.items():
            trial = Path(temporary) / name
            shutil.copytree(fresh, trial)
            report = rebind(trial, mutation)
            accepted = verify_batch_report(report, trial, authority)
            rows.append({"case": name, "expected": "reject", "observed": "accept" if accepted else "reject",
                         "result": "FAIL" if accepted else "PASS"})
        result = {
            "schema_version": "1.0", "target": TARGET,
            "valid_package_accepted": valid, "valid_cli_returncode": cli.returncode,
            "cases": rows, "rejected": sum(x["result"] == "PASS" for x in rows),
            "total": len(rows), "unsafe_accepts": sum(x["result"] == "FAIL" for x in rows),
        }
    path = OUT / "semantic-regression-results.json"
    path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if valid and cli.returncode == 0 and result["unsafe_accepts"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
