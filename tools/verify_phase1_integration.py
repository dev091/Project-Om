"""Verify Cycle 165's exact two-parent integration without changing source authority."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
import subprocess

MAIN = "9a6265a503dcaf2e56298927355859e9e8aa6b9c"
PR93 = "ff7790c7e4656c5f8422f35b1f8dce7d1b32d356"
PR92 = "488e45c475792d1dbd12133b93b11b7a2b2be961"
MERGE_ROOT = "d2f69b21c2d59b46cc1c9e6da7ba130f49d61c45"
PREVIOUS_CORRECTION = "42e59bb5ae5188f4276979b5be681c9096683b6c"
PR95 = "5132404fb232c47959bc63e8b631d49d2733e65d"
PR95_TREE = "a6c7b9538c55da7dd174eded7aa0b64b024046fc"
PR96 = "52e4a2c22fc1331a0cde1784623012c85593fefa"
PR96_TREE = "98b0985732fb5de4f300e05bd17cfc6d34c92ab9"
PR97 = "88675dd05269ac7d5eb4ed59359bf997c185d7fb"
PR97_TREE = "c0d7f713436290564c9e2e5f5574933a7d69286d"
PR98 = "44093d48c9ae6f74cb59970e111fcefa860b5276"
PR98_TREE = "7659b3b14eee1ac88bf0edb3201c78589ebe3801"
PR99 = "766fea904c2802bd8f9c8c2fd4e6e6559556f14c"
PR99_TREE = "b0c143cc9e41ae654f564e83bbe340bd510014e8"
PR101 = "03010d68807f4e89fa4b82c5d3d88d2b3b0cc6fc"
PR101_TREE = "2b67404a4a77d44ea89fee16065b5f62ba90c41f"
PR103 = "eb2bf7aeddc7abdf88dfce2ab74b07f833a099ee"
PR103_TREE = "47a1bb8431575726574ccab15f1d1a56ec7c20c5"
FAILED_PR104 = "2f8626ab3cb1b416880dee3c7c4a17a40d2f58e3"
PR105 = "80a97fc9df54c73e1ddf837803049f6d9bcaab04"
PR105_TREE = "e1a3a0a3a3548cc24d9edaab43eaf2203887e0e1"
PR94_CARRIER_WORKFLOW = "57b7d22a75a2f2c3fd2b3cccbf644e7e3a0871c4"
PR92_WORKFLOW = "85eb4fc0c11a783f35f330993b66ea7d07d15c75"
CONFLICTS_USE_PR92 = frozenset({
    "research/operations/evaluation-authority.json",
    "skills/workbench/SKILL.md",
    "src/council/repository_trust.py",
    "src/council/self_improvement.py",
})
INTEGRATION_OWNED = frozenset({
    ".github/workflows/phase1-benchmark-closure.yml",
    ".github/workflows/phase1-closure.yml",
    "tests/test_phase1_parallel_combined.py",
    "tools/verify_phase1_integration.py",
    "validation/phase1-integration-plan.md",
})
BRAHMA_SUCCESSOR_OWNED = frozenset({
    "src/brahma/phase1_benchmark.py",
    "tests/test_phase1_benchmark_route.py",
    "tools/verify_phase1_integration.py",
})
UNTRACKED_AUTHORITY_OWNED = BRAHMA_SUCCESSOR_OWNED | frozenset({".gitignore"})
CACHE_FREE_AUTHORITY_OWNED = UNTRACKED_AUTHORITY_OWNED | frozenset({
    ".github/workflows/device-case-closure-ci.yml",
    ".github/workflows/phase1-benchmark-closure.yml",
    ".github/workflows/phase1-closure.yml",
    "tools/run_phase1_benchmark.py",
})
LAUNCH_RECEIPT_OWNED = frozenset({
    "src/brahma/phase1_benchmark.py",
    "tests/test_phase1_benchmark_route.py",
    "tools/run_phase1_benchmark.py",
    "tools/verify_phase1_integration.py",
})


def git(root: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(root), *args], timeout=60)


def tree(root: Path, ref: str) -> dict[str, tuple[str, str, str]]:
    result = {}
    for row in git(root, "ls-tree", "-rz", "--full-tree", "-r", ref).split(b"\0"):
        if row:
            metadata, path = row.split(b"\t", 1)
            result[path.decode("utf-8")] = tuple(metadata.decode("ascii").split())
    return result


def expected_entry(path, main, pr93, pr92):
    base, left, right = main.get(path), pr93.get(path), pr92.get(path)
    if right == base:
        return left
    if left == base:
        return right
    if left == right:
        return left
    if path not in CONFLICTS_USE_PR92:
        raise ValueError("UNDECLARED_THREE_WAY_CONFLICT:" + path)
    return right


def audit(root: Path, ref: str) -> dict:
    if not isinstance(ref, str) or re.fullmatch(r"[0-9a-f]{40}", ref) is None:
        raise ValueError("EXACT_HEAD_REQUIRED")
    if git(root, "rev-parse", "HEAD").decode().strip() != ref:
        raise ValueError("CHECKOUT_HEAD_MISMATCH")
    parents = git(root, "show", "-s", "--format=%P", ref).decode().strip().split()
    if ref == PR95:
        if parents != [PREVIOUS_CORRECTION]:
            raise ValueError("SINGLE_DIAGNOSTIC_SUCCESSOR_PARENT_REQUIRED")
        successor_owned = frozenset()
    elif ref == PR96:
        if parents != [PR95]:
            raise ValueError("BRAHMA_SUCCESSOR_MUST_DIRECTLY_PARENT_PR95")
        if git(root, "rev-parse", PR95 + "^{tree}").decode().strip() != PR95_TREE:
            raise ValueError("PR95_TREE_MISMATCH")
        pr95 = tree(root, PR95)
        candidate_for_delta = tree(root, ref)
        if set(pr95) != set(candidate_for_delta):
            raise ValueError("BRAHMA_SUCCESSOR_PATH_SET_CHANGED")
        changed = {path for path in pr95 if pr95[path] != candidate_for_delta[path]}
        if changed != set(BRAHMA_SUCCESSOR_OWNED):
            raise ValueError("BRAHMA_SUCCESSOR_DELTA_MISMATCH:" + ",".join(sorted(changed)))
        successor_owned = BRAHMA_SUCCESSOR_OWNED
    elif ref == PR97:
        if parents != [PR96]:
            raise ValueError("BRAHMA_RECOVERY_MUST_DIRECTLY_PARENT_REJECTED_PR96")
        if git(root, "rev-parse", PR96 + "^{tree}").decode().strip() != PR96_TREE:
            raise ValueError("PR96_TREE_MISMATCH")
        pr96 = tree(root, PR96)
        candidate_for_delta = tree(root, ref)
        if set(pr96) != set(candidate_for_delta):
            raise ValueError("BRAHMA_RECOVERY_PATH_SET_CHANGED")
        changed = {path for path in pr96 if pr96[path] != candidate_for_delta[path]}
        if changed != set(BRAHMA_SUCCESSOR_OWNED):
            raise ValueError("BRAHMA_RECOVERY_DELTA_MISMATCH:" + ",".join(sorted(changed)))
        successor_owned = BRAHMA_SUCCESSOR_OWNED
    elif ref == PR98:
        if parents != [PR97]:
            raise ValueError("BRAHMA_SEMANTIC_CLOSURE_MUST_DIRECTLY_PARENT_REJECTED_PR97")
        if git(root, "rev-parse", PR97 + "^{tree}").decode().strip() != PR97_TREE:
            raise ValueError("PR97_TREE_MISMATCH")
        pr97 = tree(root, PR97)
        candidate_for_delta = tree(root, ref)
        if set(pr97) != set(candidate_for_delta):
            raise ValueError("BRAHMA_SEMANTIC_CLOSURE_PATH_SET_CHANGED")
        changed = {path for path in pr97 if pr97[path] != candidate_for_delta[path]}
        if changed != set(BRAHMA_SUCCESSOR_OWNED):
            raise ValueError("BRAHMA_SEMANTIC_CLOSURE_DELTA_MISMATCH:" + ",".join(sorted(changed)))
        successor_owned = BRAHMA_SUCCESSOR_OWNED
    elif ref == PR99:
        if parents != [PR98]:
            raise ValueError("BRAHMA_CLOSED_SCHEMA_MUST_DIRECTLY_PARENT_REJECTED_PR98")
        if git(root, "rev-parse", PR98 + "^{tree}").decode().strip() != PR98_TREE:
            raise ValueError("PR98_TREE_MISMATCH")
        pr98 = tree(root, PR98)
        candidate_for_delta = tree(root, ref)
        if set(pr98) != set(candidate_for_delta):
            raise ValueError("BRAHMA_CLOSED_SCHEMA_PATH_SET_CHANGED")
        changed = {path for path in pr98 if pr98[path] != candidate_for_delta[path]}
        if changed != set(BRAHMA_SUCCESSOR_OWNED):
            raise ValueError("BRAHMA_CLOSED_SCHEMA_DELTA_MISMATCH:" + ",".join(sorted(changed)))
        successor_owned = BRAHMA_SUCCESSOR_OWNED
    elif ref == PR101:
        if parents != [PR99]:
            raise ValueError("BRAHMA_UNTRACKED_AUTHORITY_MUST_DIRECTLY_PARENT_REJECTED_PR99")
        if git(root, "rev-parse", PR99 + "^{tree}").decode().strip() != PR99_TREE:
            raise ValueError("PR99_TREE_MISMATCH")
        pr99 = tree(root, PR99)
        candidate_for_delta = tree(root, ref)
        if set(candidate_for_delta) != set(pr99) | {".gitignore"}:
            raise ValueError("BRAHMA_UNTRACKED_AUTHORITY_PATH_SET_CHANGED")
        changed = {path for path in set(pr99) | set(candidate_for_delta)
                   if pr99.get(path) != candidate_for_delta.get(path)}
        if changed != set(UNTRACKED_AUTHORITY_OWNED):
            raise ValueError("BRAHMA_UNTRACKED_AUTHORITY_DELTA_MISMATCH:" + ",".join(sorted(changed)))
        successor_owned = UNTRACKED_AUTHORITY_OWNED
    elif parents == [PR101]:
        if parents != [PR101]:
            raise ValueError("BRAHMA_CACHE_FREE_AUTHORITY_MUST_DIRECTLY_PARENT_REJECTED_PR101")
        if git(root, "rev-parse", PR101 + "^{tree}").decode().strip() != PR101_TREE:
            raise ValueError("PR101_TREE_MISMATCH")
        pr101 = tree(root, PR101)
        candidate_for_delta = tree(root, ref)
        if set(candidate_for_delta) != set(pr101) | {"tools/run_phase1_benchmark.py"}:
            raise ValueError("BRAHMA_CACHE_FREE_AUTHORITY_PATH_SET_CHANGED")
        changed = {path for path in set(pr101) | set(candidate_for_delta)
                   if pr101.get(path) != candidate_for_delta.get(path)}
        if changed != set(CACHE_FREE_AUTHORITY_OWNED):
            raise ValueError("BRAHMA_CACHE_FREE_AUTHORITY_DELTA_MISMATCH:" + ",".join(sorted(changed)))
        successor_owned = CACHE_FREE_AUTHORITY_OWNED
    elif ref == PR105:
        if parents != [PR103]:
            raise ValueError("BRAHMA_LAUNCH_RECEIPT_MUST_DIRECTLY_PARENT_REJECTED_PR103")
        if git(root, "rev-parse", PR103 + "^{tree}").decode().strip() != PR103_TREE:
            raise ValueError("PR103_TREE_MISMATCH")
        pr103 = tree(root, PR103)
        candidate_for_delta = tree(root, ref)
        if set(candidate_for_delta) != set(pr103):
            raise ValueError("BRAHMA_LAUNCH_RECEIPT_PATH_SET_CHANGED")
        changed = {path for path in pr103 if pr103[path] != candidate_for_delta[path]}
        if changed != set(LAUNCH_RECEIPT_OWNED):
            raise ValueError("BRAHMA_LAUNCH_RECEIPT_DELTA_MISMATCH:" + ",".join(sorted(changed)))
        # The expected-integration comparison must also exempt every bounded
        # authority delta already inherited from PR103.  The exact four-file
        # comparison above remains the only delta permitted in this successor.
        successor_owned = CACHE_FREE_AUTHORITY_OWNED | LAUNCH_RECEIPT_OWNED
    else:
        if parents != [PR105]:
            raise ValueError(
                "BRAHMA_NONAUTHENTICATING_METADATA_MUST_DIRECTLY_PARENT_REJECTED_PR105")
        if git(root, "rev-parse", PR105 + "^{tree}").decode().strip() != PR105_TREE:
            raise ValueError("PR105_TREE_MISMATCH")
        pr105 = tree(root, PR105)
        candidate_for_delta = tree(root, ref)
        if set(candidate_for_delta) != set(pr105):
            raise ValueError("BRAHMA_NONAUTHENTICATING_METADATA_PATH_SET_CHANGED")
        changed = {path for path in pr105 if pr105[path] != candidate_for_delta[path]}
        if changed != set(LAUNCH_RECEIPT_OWNED):
            raise ValueError(
                "BRAHMA_NONAUTHENTICATING_METADATA_DELTA_MISMATCH:" +
                ",".join(sorted(changed)))
        successor_owned = CACHE_FREE_AUTHORITY_OWNED | LAUNCH_RECEIPT_OWNED
    merge_parents = git(root, "show", "-s", "--format=%P", MERGE_ROOT).decode().strip().split()
    if merge_parents != [PR93, PR92]:
        raise ValueError("MERGE_ROOT_EXACT_ORDERED_PARENTS_REQUIRED")
    git(root, "merge-base", "--is-ancestor", MERGE_ROOT, ref)
    main, pr93, pr92, candidate = (tree(root, x) for x in (MAIN, PR93, PR92, ref))
    paths = set(main) | set(pr93) | set(pr92) | set(candidate)
    mismatches = []
    for path in sorted(paths - INTEGRATION_OWNED - successor_owned):
        expected = expected_entry(path, main, pr93, pr92)
        if candidate.get(path) != expected:
            mismatches.append(path)
    if mismatches:
        raise ValueError("MERGE_BYTE_MISMATCH:" + ",".join(mismatches))
    for path in INTEGRATION_OWNED:
        entry = candidate.get(path)
        if entry is None or entry[0] != "100644" or entry[1] != "blob":
            raise ValueError("INTEGRATION_REGULAR_BLOB_REQUIRED:" + path)
    if candidate[".github/workflows/pr2-workbench-recovery-ci.yml"][2] != PR92_WORKFLOW:
        raise ValueError("PR92_WORKFLOW_NOT_PRESERVED")
    if PR94_CARRIER_WORKFLOW in {entry[2] for entry in candidate.values()}:
        raise ValueError("PR94_CARRIER_WORKFLOW_IMPORTED")
    exact_pr93 = sum(candidate.get(p) == v for p, v in pr93.items())
    exact_pr92 = sum(candidate.get(p) == v for p, v in pr92.items())
    conflicts = {
        p: {"pr93": pr93[p][2], "chosen_pr92": pr92[p][2]}
        for p in sorted(CONFLICTS_USE_PR92)
    }
    return {
        "schema": "om-phase1-cycle173-integration/v1",
        "status": "PASS_EXACT_TWO_PARENT_INTEGRATION",
        "head": ref,
        "tree": git(root, "rev-parse", ref + "^{tree}").decode().strip(),
        "parents": parents,
        "merge_root": MERGE_ROOT,
        "merge_root_parents": merge_parents,
        "main": MAIN,
        "input_blob_counts": {"pr93": len(pr93), "pr92": len(pr92)},
        "candidate_blob_count": len(candidate),
        "exact_pr93_entries": exact_pr93,
        "exact_pr92_entries": exact_pr92,
        "conflicts": conflicts,
        "integration_owned": sorted(INTEGRATION_OWNED),
        "brahma_successor_owned": sorted(successor_owned),
        "pr95": PR95,
        "rejected_pr96": PR96,
        "rejected_pr97": PR97,
        "rejected_pr98": PR98,
        "rejected_pr99": PR99,
        "rejected_pr101": PR101,
        "rejected_pr103": PR103,
        "failed_pr104": FAILED_PR104,
        "rejected_pr105": PR105,
        "carrier_workflow_imported": False,
        "independent_review": False,
        "phase1_complete": False,
        "source_bodies_authenticated": "0/4",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path("."))
    parser.add_argument("--ref", required=True)
    args = parser.parse_args()
    try:
        result = audit(args.repo, args.ref)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}))
        raise SystemExit(2)
    print(json.dumps(result, sort_keys=True, indent=2))
