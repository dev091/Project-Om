from __future__ import annotations

from hashlib import sha256
from pathlib import Path
import json
import subprocess


ROOT = Path(__file__).resolve().parent
CHECKOUT = ROOT / "_work" / "exact"


def load(name: str):
    return json.loads((ROOT / name).read_text())


def blob_map(name: str) -> dict[str, str]:
    return {
        item["path"]: item["sha"]
        for item in load(name)["tree"]
        if item["type"] == "blob"
    }


def changed(base: dict[str, str], candidate: dict[str, str]) -> set[str]:
    return {path for path in base.keys() | candidate.keys() if base.get(path) != candidate.get(path)}


def git_blob(path: Path) -> str:
    return subprocess.check_output(["git", "hash-object", str(path)], text=True).strip()


def local_tree_check(remote: dict[str, str]) -> dict:
    local_paths = {
        str(path.relative_to(CHECKOUT))
        for path in CHECKOUT.rglob("*")
        if path.is_file() and ".git" not in path.parts and "__pycache__" not in path.parts
        and path.suffix != ".pyc"
    }
    missing = sorted(set(remote) - local_paths)
    extra = sorted(local_paths - set(remote))
    mismatches = sorted(
        path for path in set(remote) & local_paths
        if git_blob(CHECKOUT / path) != remote[path]
    )
    computed_tree = subprocess.check_output(
        ["git", "-C", str(CHECKOUT), "write-tree"], text=True
    ).strip()
    return {
        "remote_blob_count": len(remote),
        "matched_blob_count": len(remote) - len(missing) - len(mismatches),
        "missing": missing,
        "extra": extra,
        "mismatches": mismatches,
        "computed_tree": computed_tree,
        "expected_tree": "38bf9c5d6219f703ba285abff26fedb2ff6de0fe",
        "pass": not missing and not extra and not mismatches
        and computed_tree == "38bf9c5d6219f703ba285abff26fedb2ff6de0fe",
    }


def published_artifact_check(remote: dict[str, str], local_root: Path, prefix: str) -> dict:
    files = sorted(
        path for path in local_root.rglob("*")
        if path.is_file() and "_work" not in path.parts and "__pycache__" not in path.parts
        and path.suffix != ".pyc"
    )
    rows = []
    for path in files:
        relative = str(path.relative_to(local_root))
        repository_path = prefix + relative
        actual = git_blob(path)
        expected = remote.get(repository_path)
        rows.append({
            "path": relative,
            "repository_path": repository_path,
            "expected_git_blob": expected,
            "actual_git_blob": actual,
            "matched": expected == actual,
        })
    return {
        "file_count": len(rows),
        "matched": sum(row["matched"] for row in rows),
        "mismatches": [row for row in rows if not row["matched"]],
        "pass": all(row["matched"] for row in rows),
    }


def nested_sha256_manifest(root: Path, manifest_name: str = "SHA256SUMS") -> dict:
    rows = []
    for line in (root / manifest_name).read_text().splitlines():
        if not line.strip():
            continue
        expected, relative = line.split(None, 1)
        path = root / relative
        actual = sha256(path.read_bytes()).hexdigest()
        rows.append({"path": relative, "expected": expected, "actual": actual, "matched": expected == actual})
    return {"count": len(rows), "matched": sum(r["matched"] for r in rows), "pass": all(r["matched"] for r in rows)}


def json_manifest(root: Path, manifest_name: str) -> dict:
    manifest = json.loads((root / manifest_name).read_text())
    rows = []
    for item in manifest["files"]:
        path = root / item["path"]
        actual = sha256(path.read_bytes()).hexdigest()
        rows.append({
            "path": item["path"],
            "sha256_matched": actual == item["sha256"],
            "size_matched": path.stat().st_size == item["size_bytes"],
        })
    return {
        "declared_count": manifest["file_count"],
        "checked_count": len(rows),
        "pass": len(rows) == manifest["file_count"] and all(r["sha256_matched"] and r["size_matched"] for r in rows),
    }


main = blob_map("remote-main-tree.json")
pr1 = blob_map("remote-pr1-tree.json")
pr2 = blob_map("remote-pr2-tree.json")
prior_pr3 = blob_map("remote-prior-pr3-tree.json")
published = blob_map("remote-pr3-tree.json")
operations = blob_map("integration-artifact-tree.json")
pr1_paths = changed(main, pr1)
pr2_paths = changed(main, pr2)
prior_paths = changed(main, prior_pr3)
retained_pr3_paths = {
    "docs/CHAT-WORKBENCH-STAGE1.md",
    "src/council/parallel_executor.py",
    "tests/test_parallel_executor.py",
    "tests/test_phase1_combined.py",
    "tests/test_phase1_parallel_combined.py",
    "validation/phase1-integration-plan.md",
}
commit = load("remote-pr3-commit.json")
pr_snapshot = load("pr3-snapshot.json")["pull_request"]

result = {
    "schema_version": "1.0",
    "target": {
        "head": commit["sha"],
        "tree": commit["tree"]["sha"],
        "parents": [p["sha"] for p in commit["parents"]],
        "expected_parents": [
            "4331fba306b141de4b4ab7ae052e821e52a3dff8",
            "934fc0194b014b65588191f61ec698ffe1d864d0",
            "5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d",
        ],
        "pr_open": pr_snapshot["state"] == "open",
        "pr_draft": pr_snapshot["draft"] is True,
        "pr_unmerged": pr_snapshot["merged"] is False,
        "pr_head_matches": pr_snapshot["head_sha"] == commit["sha"],
    },
    "local_exact_tree": local_tree_check(published),
    "source_heads": {
        "pr1_changed_paths": len(pr1_paths),
        "pr2_changed_paths": len(pr2_paths),
        "overlap": sorted(pr1_paths & pr2_paths),
        "pr1_substitutions": sorted(path for path in pr1_paths if published.get(path) != pr1.get(path)),
        "pr2_substitutions": sorted(path for path in pr2_paths if published.get(path) != pr2.get(path)),
        "obsolete_v1_absent": "src/brahma/pna_trust_manifest.v1.json" not in published,
        "v2_manifest_exact": published.get("src/brahma/pna_trust_manifest.v2.json") == "316db32eedbdb6c14996d281883ed60f8911613d",
        "retained_pr3_only_paths": sorted(retained_pr3_paths),
        "retained_pr3_mismatches": sorted(
            path for path in retained_pr3_paths
            if published.get(path) != prior_pr3.get(path)
            and path not in {"tests/test_phase1_combined.py", "tests/test_phase1_parallel_combined.py", "validation/phase1-integration-plan.md"}
        ),
        "prior_obsolete_v1_removed": "src/brahma/pna_trust_manifest.v1.json" in prior_paths
        and "src/brahma/pna_trust_manifest.v1.json" not in published,
    },
    "evidence": {
        "integration_commit": load("integration-artifact-commit.json")["sha"],
        "pr2_metrology_commit": load("pr2-metrology-artifact-commit.json")["sha"],
        "pr1_review_commit": load("pr1-evidence-commit.json")["sha"],
        "integration_local_blobs": published_artifact_check(
            operations, ROOT.parent / "pr3_integration",
            "research/operations/cycles/20260912T094346Z-cycle50-artifacts/pr3_integration/",
        ),
        "pr2_metrology_local_blobs": published_artifact_check(
            operations, ROOT.parent / "pr2_metrology",
            "research/operations/cycles/20260912T094346Z-cycle50-artifacts/pr2_metrology/",
        ),
        "pr1_safety_local_blobs": published_artifact_check(
            operations, ROOT.parent.parent / "cycle46" / "pr1_safety_recovery",
            "research/operations/cycles/20260912T060617Z-cycle46-artifacts/pr1_safety_recovery/",
        ),
        "pr1_metrology_local_blobs": published_artifact_check(
            operations, ROOT.parent.parent / "cycle46" / "pr1_metrology",
            "research/operations/cycles/20260912T060617Z-cycle46-artifacts/pr1_metrology/",
        ),
        "integration_sha256_manifest": nested_sha256_manifest(ROOT.parent / "pr3_integration"),
        "pr2_metrology_sha256_manifest": json_manifest(ROOT.parent / "pr2_metrology", "artifact-manifest.json"),
    },
}

result["pass"] = (
    result["target"]["head"] == "d2800e79b6cea92058e587e860553d44f3442fcf"
    and result["target"]["tree"] == "38bf9c5d6219f703ba285abff26fedb2ff6de0fe"
    and result["target"]["parents"] == result["target"]["expected_parents"]
    and all(result["target"][k] for k in ("pr_open", "pr_draft", "pr_unmerged", "pr_head_matches"))
    and result["local_exact_tree"]["pass"]
    and len(pr1_paths) == 19 and len(pr2_paths) == 22
    and not result["source_heads"]["overlap"]
    and not result["source_heads"]["pr1_substitutions"]
    and not result["source_heads"]["pr2_substitutions"]
    and result["source_heads"]["obsolete_v1_absent"]
    and result["source_heads"]["v2_manifest_exact"]
    and not result["source_heads"]["retained_pr3_mismatches"]
    and result["source_heads"]["prior_obsolete_v1_removed"]
    and all(v["pass"] for k, v in result["evidence"].items() if isinstance(v, dict) and "pass" in v)
)

(ROOT / "authentication-results.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
print(json.dumps({
    "pass": result["pass"],
    "target": result["target"],
    "local_exact_tree": result["local_exact_tree"],
    "source_counts": {"pr1": len(pr1_paths), "pr2": len(pr2_paths), "overlap": len(pr1_paths & pr2_paths)},
    "evidence": {k: v.get("matched", v.get("checked_count", v.get("count"))) for k, v in result["evidence"].items() if isinstance(v, dict)},
}, indent=2))
raise SystemExit(0 if result["pass"] else 1)
