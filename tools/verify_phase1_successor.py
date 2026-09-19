"""Read-only successor-layout check after the separately reviewed PR89 repair.

Keep the original PR88 addition-only auditors unchanged: they verify their
historical target. This check binds current additions to all exact PR89 bytes.
No authentication/acceptance authority is issued by a layout report.
"""
from __future__ import annotations
import argparse
from hashlib import sha256
import json
from pathlib import Path
import subprocess

BASE = "b260c839bbe0c62ef8848c330a44b57a6d221557"
PRE_REPAIR = "46223a92b0984fdf8b2ba47d9d7454b3eb1fd76d"
REPAIR_PATHS = frozenset({"src/council/source_mapping.py", "tests/test_source_body_shared_key_mapping.py"})
ADDITIONS = frozenset({
    "src/brahma/phase1.py", "src/vishnu/water_reference.py", "benchmarks/phase1_water_request.json",
    "tools/validate_context_publication.py", "tests/test_context_publication.py",
    "tools/verify_phase1_successor.py", "tests/test_phase1_preview.py",
    "tests/test_phase1_successor.py", ".github/workflows/phase1-closure.yml",
    "docs/phase1-closure-candidate.md",
})


def git(*args: str) -> bytes:
    return subprocess.check_output(["git", *args], stderr=subprocess.PIPE, timeout=30)


def tree(ref: str) -> dict:
    result = {}
    for row in git("ls-tree", "-rz", "--full-tree", ref).split(b"\0"):
        if row:
            meta, path = row.split(b"\t", 1)
            result[path.decode("utf-8")] = tuple(meta.decode("ascii").split())
    return result


def check(base: dict, target: dict, allowed: frozenset = ADDITIONS) -> dict:
    if any(target.get(path) != entry for path, entry in base.items()):
        raise ValueError("PASSED_PR89_BYTES_CHANGED_OR_REMOVED")
    added = set(target) - set(base)
    if added != set(allowed):
        raise ValueError("ADDITIVE_SCOPE_MISMATCH")
    if any(target[path][0:2] != ("100644", "blob") for path in added):
        raise ValueError("REGULAR_ADDITION_REQUIRED")
    return {"base_files_preserved": len(base), "addition_count": len(added),
            "added_paths": sorted(added), "unexpected_changes": 0}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    repo = Path.cwd().resolve()
    if output == repo or repo in output.parents:
        parser.error("report output must be outside the checkout")
    try:
        head = git("rev-parse", "HEAD").decode().strip()
        git("merge-base", "--is-ancestor", BASE, head)
        pre, base, target = tree(PRE_REPAIR), tree(BASE), tree(head)
        changed = {p for p in set(pre) | set(base) if pre.get(p) != base.get(p)}
        if changed != REPAIR_PATHS:
            raise ValueError("PR89_REPAIR_SCOPE_MISMATCH")
        result = check(base, target)
        git("diff", "--exit-code", head)
        git("diff", "--cached", "--exit-code", head)
        if git("rev-parse", "HEAD").decode().strip() != head:
            raise ValueError("HEAD_MOVED")
        result.update({"result": "PASS_PR89_PRESERVATION_AND_DECLARED_ADDITIONS", "head": head,
            "tree": git("rev-parse", head+"^{tree}").decode().strip(), "base": BASE,
            "historical_repair_paths": sorted(changed),
            "addition_blobs": {p: target[p][2] for p in sorted(ADDITIONS)},
            "independent_review": False, "phase1_complete": False})
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        result = {"result": "REJECT", "reason": str(exc), "phase1_complete": False}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, sort_keys=True, indent=2)+"\n")
    print(json.dumps(result))
    return 0 if result["result"].startswith("PASS_") else 2


if __name__ == "__main__":
    raise SystemExit(main())
