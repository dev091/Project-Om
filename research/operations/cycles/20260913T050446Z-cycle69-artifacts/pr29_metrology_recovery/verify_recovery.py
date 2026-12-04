#!/usr/bin/env python3
"""Verify Cycle 69 PR29 recovery replay and locally retained evidence."""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / "cycle69/pr29_metrology_recovery"
REPO = BASE / "repo"
REPLAY = BASE / "replay"
PRIOR = ROOT / "cycle69/pr29_metrology/artifacts"
PRIOR_RUN = PRIOR / "run-a"
SAFETY = ROOT / "cycle69/pr29_safety_recovery/artifacts"
EXPECTED_HEAD = "ad4f55ca571ffc5f08d68ed647dc33a57a35d058"
EXPECTED_TREE = "a04dfcd2a47b10b0bd5d232f5a9bb644859fb906"
EXPECTED_PARENT = "88f0617d4c6bed4fe08c279a6e823f4cc19a480c"
EXPECTED_BINDINGS = (
    ("src/brahma/evidence_adapter.py", "100644", "65606be67d213d8af5234c697520037045f204b1", 32938, "6ca55d017d8dbae5cc0c98c7b7dab669476be86cfff70dde5d2d50b2ffbadb2d"),
    ("src/brahma/evidence_package_manifest.v2.json", "100644", "79d1f0e5af2d0383edb60e4a9328c8d6a3c060a7", 1423, "7ff0e2580c3fd29d673c095153b8483038ab50f502c18318d6f7f9d24bc21a18"),
    ("src/council/trusted_pr_observation.py", "100644", "952de35dca8ba7dca140a9bca7978cc565c4786e", 24602, "c66202c60d7d13c8bdb27ecf3ecc0b82048e1435b66be3eb3b1973d9a96bc484"),
    ("tests/fixtures/controller/cycle68-pr28-safety-provenance.json", "100644", "564fffbd5e7fef72dd793972ef901e9abd49321b", 3978, "0de495fff421a752850f12c685c95a6307109acf386b0c4b08e0a88233de4887"),
    ("tests/test_brahma_remote_binding_controller.py", "100644", "5554061fd61aeb26b254b2caec396b43e387b0ff", 18799, "322f2570c4e51f143212f6d2ab4743b49a7df62ca8f59b3a4896149dc374b366"),
    ("tests/test_brahma_safe_water_contract.py", "100644", "8bdb50cbd1f3864675a0bb5998eef35befda42c1", 35646, "9fe220fd318195790be6f7505472c72bf61cefd968ee1e2bae93fc9ee3b44b34"),
)


def digest(path: Path) -> dict[str, object]:
    raw = path.read_bytes()
    return {"bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def git(*args: str) -> str:
    return subprocess.run(
        ["/usr/bin/git", "-C", str(REPO), *args],
        check=True, capture_output=True, text=True,
    ).stdout.strip()


def verify_manifest(manifest: Path, directory: Path) -> dict[str, object]:
    payload = json.loads(manifest.read_text(encoding="utf-8"))
    checks = []
    for entry in payload["artifacts"]:
        path = directory / entry["path"]
        actual = digest(path)
        blob = subprocess.run(
            ["/usr/bin/git", "hash-object", str(path)],
            check=True, capture_output=True, text=True,
        ).stdout.strip()
        passed = (
            blob == entry["blob"]
            and actual["bytes"] == entry["bytes"]
            and actual["sha256"] == entry["sha256"]
        )
        checks.append({
            "path": entry["path"], "blob": blob,
            "bytes": actual["bytes"], "sha256": actual["sha256"],
            "pass": passed,
        })
    return {
        "manifest": {**digest(manifest), "blob": subprocess.run(
            ["/usr/bin/git", "hash-object", str(manifest)],
            check=True, capture_output=True, text=True,
        ).stdout.strip()},
        "entries": len(checks),
        "passed": sum(item["pass"] for item in checks),
        "failed": sum(not item["pass"] for item in checks),
        "checks": checks,
    }


def normalize_json(value: object) -> object:
    dynamic = {
        "started_at", "completed_at", "child_pid", "parent_pid", "issuer_pid",
        "current_pid", "pid", "observation_epoch", "package_epoch",
    }
    if isinstance(value, dict):
        return {k: normalize_json(v) for k, v in value.items() if k not in dynamic}
    if isinstance(value, list):
        return [normalize_json(v) for v in value]
    return value


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def normalize_log(path: Path) -> bytes:
    text = path.read_text(encoding="utf-8")
    return re.sub(
        r"Ran (\d+) tests? in [0-9.]+s",
        r"Ran \1 tests in <SECONDS>s",
        text,
    ).encode()


def main() -> None:
    receipt = json.loads((REPLAY / "replay-receipt.json").read_text())
    bindings = []
    for path, mode, blob, size, expected_sha256 in EXPECTED_BINDINGS:
        raw = (REPO / path).read_bytes()
        actual_mode, _, actual_blob, _ = git("ls-tree", "HEAD", "--", path).split()
        row = {
            "path": path, "mode": actual_mode, "blob": actual_blob,
            "bytes": len(raw), "sha256": sha256(raw).hexdigest(),
        }
        row["pass"] = row == {
            "path": path, "mode": mode, "blob": blob,
            "bytes": size, "sha256": expected_sha256,
        }
        bindings.append(row)

    comparisons = {}
    for name in ("retained", "fresh"):
        new = canonical(normalize_json(json.loads((REPLAY / f"{name}.json").read_text())))
        old = canonical(normalize_json(json.loads((PRIOR_RUN / f"{name}.json").read_text())))
        comparisons[name] = {
            "new_normalized_sha256": sha256(new).hexdigest(),
            "prior_run_a_normalized_sha256": sha256(old).hexdigest(),
            "equal": new == old,
        }
    for name in ("focused", "affected", "full", "startup", "safe_water", "water_reference"):
        new = normalize_log(REPLAY / f"{name}.log")
        old = normalize_log(PRIOR_RUN / f"{name}.log")
        comparisons[name] = {
            "new_normalized_sha256": sha256(new).hexdigest(),
            "prior_run_a_normalized_sha256": sha256(old).hexdigest(),
            "equal": new == old,
        }

    evidence = {
        "schema_version": "project-om.cycle69-pr29-metrology-recovery-local.v1",
        "target": {
            "authenticated_remote_head": EXPECTED_HEAD,
            "local_reconstruction_commit": git("rev-parse", "HEAD"),
            "tree": git("rev-parse", "HEAD^{tree}"),
            "parent": git("show", "-s", "--format=%P", "HEAD"),
            "tracked_clean": not bool(git("status", "--short", "--untracked-files=no")),
            "bindings_passed": sum(x["pass"] for x in bindings),
            "bindings_total": len(bindings),
            "bindings": bindings,
        },
        "replay_receipt": {**digest(REPLAY / "replay-receipt.json"), **receipt},
        "comparison_to_authenticated_prior_run_a": comparisons,
        "safety_manifest_local_copy": verify_manifest(
            SAFETY / "artifact-manifest.json", SAFETY,
        ),
        "prior_metrology_manifest_local_copy": verify_manifest(
            PRIOR / "artifact-manifest.json", PRIOR,
        ),
        "pass": (
            receipt["decision"] == "PASS_BOUNDED"
            and receipt["target"]["tree"] == EXPECTED_TREE
            and receipt["target"]["parents"] == [EXPECTED_PARENT]
            and all(item["pass"] for item in bindings)
            and all(item["equal"] for item in comparisons.values())
        ),
    }
    (Path(__file__).parent / "local-verification.json").write_text(
        json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8",
    )
    raise SystemExit(0 if evidence["pass"] else 1)


if __name__ == "__main__":
    main()
