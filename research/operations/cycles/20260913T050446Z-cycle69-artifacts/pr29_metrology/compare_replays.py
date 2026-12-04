#!/usr/bin/env python3
"""Compare two Cycle69 replay outputs and verify local evidence bindings."""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "cycle69/pr29_metrology"
RUNS = {name: BASE / name for name in ("run-a", "run-b")}
EXPECTED_BINDINGS = [
    ("src/brahma/evidence_adapter.py", "100644", "65606be67d213d8af5234c697520037045f204b1", 32938, "6ca55d017d8dbae5cc0c98c7b7dab669476be86cfff70dde5d2d50b2ffbadb2d"),
    ("src/brahma/evidence_package_manifest.v2.json", "100644", "79d1f0e5af2d0383edb60e4a9328c8d6a3c060a7", 1423, "7ff0e2580c3fd29d673c095153b8483038ab50f502c18318d6f7f9d24bc21a18"),
    ("src/council/trusted_pr_observation.py", "100644", "952de35dca8ba7dca140a9bca7978cc565c4786e", 24602, "c66202c60d7d13c8bdb27ecf3ecc0b82048e1435b66be3eb3b1973d9a96bc484"),
    ("tests/fixtures/controller/cycle68-pr28-safety-provenance.json", "100644", "564fffbd5e7fef72dd793972ef901e9abd49321b", 3978, "0de495fff421a752850f12c685c95a6307109acf386b0c4b08e0a88233de4887"),
    ("tests/test_brahma_remote_binding_controller.py", "100644", "5554061fd61aeb26b254b2caec396b43e387b0ff", 18799, "322f2570c4e51f143212f6d2ab4743b49a7df62ca8f59b3a4896149dc374b366"),
    ("tests/test_brahma_safe_water_contract.py", "100644", "8bdb50cbd1f3864675a0bb5998eef35befda42c1", 35646, "9fe220fd318195790be6f7505472c72bf61cefd968ee1e2bae93fc9ee3b44b34"),
]


def digest(path: Path) -> dict[str, object]:
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["/usr/bin/git", "-C", str(repo), *args],
        check=True, capture_output=True, text=True,
    ).stdout.strip()


def normalize_json(value: object) -> object:
    dynamic = {
        "started_at", "completed_at", "child_pid", "parent_pid", "issuer_pid",
        "current_pid", "pid", "observation_epoch", "package_epoch",
    }
    if isinstance(value, dict):
        return {
            key: normalize_json(item)
            for key, item in value.items()
            if key not in dynamic
        }
    if isinstance(value, list):
        return [normalize_json(item) for item in value]
    return value


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def normalize_log(raw: bytes) -> bytes:
    text = raw.decode("utf-8")
    text = re.sub(r"Ran (\d+) tests? in [0-9.]+s", r"Ran \1 tests in <SECONDS>s", text)
    return text.encode()


def verify_manifest(manifest: Path, directory: Path) -> dict[str, object]:
    payload = json.loads(manifest.read_text())
    entries = payload["artifacts"]
    checks = []
    for entry in entries:
        path = directory / entry["path"]
        actual = digest(path)
        blob = subprocess.run(
            ["/usr/bin/git", "hash-object", str(path)],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
        checks.append({
            "path": entry["path"],
            "expected_blob": entry["blob"],
            "actual_blob": blob,
            "expected_bytes": entry["bytes"],
            "actual_bytes": actual["bytes"],
            "expected_sha256": entry["sha256"],
            "actual_sha256": actual["sha256"],
            "verified": (
                blob == entry["blob"]
                and actual["bytes"] == entry["bytes"]
                and actual["sha256"] == entry["sha256"]
            ),
        })
    manifest_actual = digest(manifest)
    manifest_blob = subprocess.run(
        ["/usr/bin/git", "hash-object", str(manifest)],
        check=True, capture_output=True, text=True,
    ).stdout.strip()
    return {
        "manifest_blob": manifest_blob,
        "manifest_bytes": manifest_actual["bytes"],
        "manifest_sha256": manifest_actual["sha256"],
        "entries_verified": sum(item["verified"] for item in checks),
        "entries_total": len(checks),
        "checks": checks,
    }


def main() -> None:
    bindings: dict[str, object] = {}
    for run_name, root in RUNS.items():
        repo = root / "repo"
        values = []
        for path, mode, blob, size, expected_sha in EXPECTED_BINDINGS:
            raw = (repo / path).read_bytes()
            record = {
                "path": path,
                "expected_mode": mode,
                "actual_mode": git(repo, "ls-tree", "HEAD", "--", path).split()[0],
                "expected_blob": blob,
                "actual_blob": git(repo, "hash-object", path),
                "expected_bytes": size,
                "actual_bytes": len(raw),
                "expected_sha256": expected_sha,
                "actual_sha256": sha256(raw).hexdigest(),
            }
            record["verified"] = all((
                record["actual_mode"] == mode,
                record["actual_blob"] == blob,
                record["actual_bytes"] == size,
                record["actual_sha256"] == expected_sha,
            ))
            values.append(record)
        bindings[run_name] = {
            "tree": git(repo, "rev-parse", "HEAD^{tree}"),
            "parent": git(repo, "show", "-s", "--format=%P", "HEAD"),
            "tracked_clean": not bool(git(repo, "status", "--short", "--untracked-files=no")),
            "bindings_verified": sum(item["verified"] for item in values),
            "bindings_total": len(values),
            "bindings": values,
        }

    comparisons = {}
    for name in ("retained", "fresh"):
        paths = [RUNS[key] / f"output/{name}.json" for key in RUNS]
        raws = [path.read_bytes() for path in paths]
        norms = [canonical(normalize_json(json.loads(raw))) for raw in raws]
        comparisons[name] = {
            "raw": [
                {"bytes": len(raw), "sha256": sha256(raw).hexdigest()}
                for raw in raws
            ],
            "normalized_sha256": [sha256(raw).hexdigest() for raw in norms],
            "normalized_equal": norms[0] == norms[1],
        }
    for name in ("focused", "affected", "full", "startup", "safe_water", "water_reference"):
        paths = [RUNS[key] / f"output/{name}.log" for key in RUNS]
        raws = [path.read_bytes() for path in paths]
        norms = [normalize_log(raw) for raw in raws]
        comparisons[name] = {
            "raw": [
                {"bytes": len(raw), "sha256": sha256(raw).hexdigest()}
                for raw in raws
            ],
            "normalized_sha256": [sha256(raw).hexdigest() for raw in norms],
            "normalized_equal": norms[0] == norms[1],
        }
    waters = [
        digest(RUNS[key] / "output/water-a.json")
        for key in RUNS
    ]
    comparisons["water_output"] = {
        "runs": waters,
        "byte_equal": (
            RUNS["run-a"].joinpath("output/water-a.json").read_bytes()
            == RUNS["run-b"].joinpath("output/water-a.json").read_bytes()
        ),
    }

    safety_dir = ROOT / "cycle69/pr29_safety_recovery/artifacts"
    implementation_dir = ROOT / "cycle68/pr28_process_remediation/artifacts"
    evidence = {
        "target_bindings": bindings,
        "comparisons": comparisons,
        "safety_manifest": verify_manifest(
            safety_dir / "artifact-manifest.json", safety_dir
        ),
        "implementation_manifest": verify_manifest(
            implementation_dir / "artifact-manifest.json", implementation_dir
        ),
    }
    output = BASE / "artifacts/comparison-and-local-evidence.json"
    output.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
