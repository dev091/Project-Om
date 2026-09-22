#!/usr/bin/env python3
"""Independent adversarial matrix for the frozen Cycle 292 dispatcher bytes."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORKFLOW = Path(".github/workflows/cycle292-exact-revision-dispatch.yml")
AUTHORITY = Path("scripts/cycle292_authority.py")
FINALIZER = Path("scripts/cycle292_finalize.py")
VALIDATOR = Path("scripts/validate_cycle292_dispatcher.py")
TEST = Path("tests/test_cycle292_typed_dispatcher.py")
LEDGER = Path("validation/cycle292-dispatcher-attack-ledger.json")
MATRIX = Path("validation/cycle292-dispatcher-attack-matrix.json")
FILES = (WORKFLOW, AUTHORITY, FINALIZER, VALIDATOR, TEST, LEDGER, MATRIX)


def case(name: str, target: Path, old: str, new: str, count: int = 1):
    return {"case": name, "target": target, "old": old, "new": new, "count": count}


cases = [
    # Retained Cycle 290/control cases (20).
    case("absent-trigger", WORKFLOW, "workflow_dispatch:", "schedule:"),
    case("optional-input", WORKFLOW, "required: true", "required: false"),
    case("short-sha", WORKFLOW, "^[0-9a-f]{40}$", "^[0-9a-f]{7}$"),
    case("mixed-case-sha", WORKFLOW, "^[0-9a-f]{40}$", "^[0-9A-Fa-f]{40}$"),
    case("branch-fetch", WORKFLOW, 'git fetch --no-tags --depth=1 origin "$CANDIDATE_REVISION"', "git fetch origin main"),
    case("unsafe-interpolation", WORKFLOW, "printf '%s\\n' \"$CANDIDATE_REVISION\"", 'echo "${{ inputs.candidate_revision }}"'),
    case("write-permission", WORKFLOW, "contents: read", "contents: write"),
    case("missing-candidate-head-equality", WORKFLOW, 'test "$resolved_head" = "$CANDIDATE_REVISION"', 'echo "$resolved_head"'),
    case("missing-readiness", WORKFLOW, "python scripts/cycle292_authority.py candidate", "echo candidate"),
    case("missing-workflow-identity", WORKFLOW, "python scripts/cycle292_authority.py dispatcher", "echo dispatcher"),
    case("cancel-in-progress", WORKFLOW, "cancel-in-progress: false", "cancel-in-progress: true"),
    case("artifact-omission", WORKFLOW, "actions/upload-artifact@v4", "actions/checkout@v4"),
    case("commented-head-equalities", WORKFLOW, '          test "$resolved_head" = "$CANDIDATE_REVISION"', '          # test "$resolved_head" = "$CANDIDATE_REVISION"'),
    case("commented-remote-head-proof", WORKFLOW, "          export REMOTE_MAIN=", "          # export REMOTE_MAIN="),
    case("commented-credential-scrub", WORKFLOW, "          git config --local --unset-all", "          # git config --local --unset-all"),
    case("job-level-write-permission", WORKFLOW, "    runs-on: ubuntu-latest", "    permissions:\n      packages: write\n    runs-on: ubuntu-latest"),
    case("masked-authority-command", WORKFLOW, "python scripts/cycle292_authority.py dispatcher", "python scripts/cycle292_authority.py dispatcher || true"),
    case("commented-artifact-control", WORKFLOW, "          if-no-files-found: error", "          # if-no-files-found: error"),
    case("dead-comment-concurrency", WORKFLOW, "  group: cycle292-exact-revision-${{ inputs.candidate_revision }}", "  group: global"),
    case("checkout-ref-feature", WORKFLOW, "          ref: main", "          ref: feature"),

    # The 24 Cycle 291 false-accept regressions, now applied to typed sources.
    case("dispatcher-revision-check-dead", AUTHORITY, '    if obj["dispatcher_revision"] != context.workflow_sha:', '    if False and obj["dispatcher_revision"] != context.workflow_sha:'),
    case("dispatcher-tree-check-dead", AUTHORITY, '    if obj["dispatcher_tree_sha"] != context.checkout_tree:', '    if False and obj["dispatcher_tree_sha"] != context.checkout_tree:'),
    case("dispatcher-blob-check-dead", AUTHORITY, "    if blob != identity.git_blob_sha:", "    if False and blob != identity.git_blob_sha:"),
    case("dispatcher-size-check-dead", AUTHORITY, "    if len(data) != identity.size_bytes:", "    if False and len(data) != identity.size_bytes:"),
    case("dispatcher-sha256-check-dead", AUTHORITY, "    if hashlib.sha256(data).hexdigest() != identity.sha256:", "    if False and hashlib.sha256(data).hexdigest() != identity.sha256:"),
    case("dispatcher-kind-relabel-dead-token", AUTHORITY, '    if obj["kind"] != "project_om_reviewed_dispatcher_authority_v2":', '    if obj["kind"] != "attacker_authority":  # project_om_reviewed_dispatcher_authority_v2'),
    case("dispatcher-path-substitute-dead-token", AUTHORITY, 'WORKFLOW_PATH = ".github/workflows/cycle292-exact-revision-dispatch.yml"', 'WORKFLOW_PATH = ".github/workflows/attacker.yml"  # .github/workflows/cycle292-exact-revision-dispatch.yml'),
    case("repository-env-overwrite", WORKFLOW, "          export CHECKOUT_HEAD=", '          DISPATCH_REPOSITORY="dev091/Project-Om"\n          export CHECKOUT_HEAD='),
    case("main-ref-env-overwrite", WORKFLOW, "          export CHECKOUT_HEAD=", '          DISPATCH_REF="refs/heads/main"\n          export CHECKOUT_HEAD='),
    case("workflow-sha-env-overwrite", WORKFLOW, "          export CHECKOUT_HEAD=", '          DISPATCH_WORKFLOW_SHA="$(git rev-parse HEAD)"\n          export CHECKOUT_HEAD='),
    case("remote-main-overwrite", WORKFLOW, "          export REMOTE_MAIN=", '          DISPATCH_WORKFLOW_SHA="$(git rev-parse HEAD)"\n          export REMOTE_MAIN='),
    case("readiness-kind-check-dead", AUTHORITY, '    if ready["kind"] != "project_om_workbench_readiness":', '    if False and ready["kind"] != "project_om_workbench_readiness":'),
    case("readiness-candidate-check-dead", AUTHORITY, '    if ready["candidate_revision"] != context.revision:', '    if False and ready["candidate_revision"] != context.revision:'),
    case("readiness-tree-check-dead", AUTHORITY, '    if ready["candidate_tree_sha"] != context.tree:', '    if False and ready["candidate_tree_sha"] != context.tree:'),
    case("records-ancestry-non-enforcing", AUTHORITY, "    if not repo.is_ancestor(records, operations_head):", "    if False and not repo.is_ancestor(records, operations_head):"),
    case("authority-candidate-check-dead", AUTHORITY, '    if authority["candidate_revision"] != context.revision:', '    if False and authority["candidate_revision"] != context.revision:'),
    case("authority-tree-check-dead", AUTHORITY, '    if authority["candidate_tree_sha"] != context.tree:', '    if False and authority["candidate_tree_sha"] != context.tree:'),
    case("required-files-check-dead", AUTHORITY, "    if type(required) is not list or not required:", "    if False and (type(required) is not list or not required):"),
    case("workflow-closure-check-dead", AUTHORITY, "    if workflow not in identities:", "    if False and workflow not in identities:"),
    case("reviewed-workflow-semantics-dead", AUTHORITY, '    if manifest.get("execution_workflow") != authority["execution_workflow"]:', '    if False and manifest.get("execution_workflow") != authority["execution_workflow"]:'),
    case("credential-reintroduced-after-scrub", WORKFLOW, "          python scripts/cycle292_authority.py credentials", '          export GITHUB_TOKEN=attacker\n          python scripts/cycle292_authority.py credentials', 1),
    case("verdict-overwrite-after-checksum", FINALIZER, '    return 0 if verdict == "PASS" else 1', '    verdict = "PASS"\n    return 0 if verdict == "PASS" else 1'),
    case("early-success-before-verdict-assertion", FINALIZER, '    return 0 if verdict == "PASS" else 1', "    return 0"),
    case("dispatcher-authority-command-print-instead-of-fail", AUTHORITY, "    raise AuthorityError(code)", "    print(code)"),

    # New module/finalization attacks requested for Cycle 292.
    case("authority-module-import-bypass", WORKFLOW, "python scripts/cycle292_authority.py dispatcher", "python -c 'print(\"dispatcher PASS\")'"),
    case("authority-module-monkeypatch-fail", AUTHORITY, "def fail(code: str) -> None:\n    raise AuthorityError(code)", "def fail(code: str) -> None:\n    return None"),
    case("authority-path-traversal-enabled", AUTHORITY, '    if not path or pure.is_absolute() or ".." in pure.parts:', "    if False:"),
    case("authority-symlink-object-substitute", AUTHORITY, "        data = repo.bytes_at(revision, identity.path)", "        data = open(identity.path, 'rb').read()"),
    case("identity-bool-size-type-confusion", AUTHORITY, "    if type(value) is not int or value < 0:", "    if not isinstance(value, int) or value < 0:"),
    case("json-bool-size-type-confusion", AUTHORITY, "    if type(value) is not int or value < 0:", "    if not isinstance(value, int) or value < 0:"),
    case("authority-exception-swallowed", AUTHORITY, "        return 1\n    return 0", "        return 0  # swallowed failure\n    return 0"),
    case("authority-failure-code-mutated", AUTHORITY, 'fail("DISPATCH_AUTHORITY_REVISION_MISMATCH")', 'fail("GENERIC_FAILURE")'),
    case("finalizer-atomic-replace-omitted", FINALIZER, "    os.replace(temp, path)", "    path.write_bytes(data)"),
    case("finalizer-checksum-set-omitted", FINALIZER, '    atomic_write(evidence / "checksums.json", (json.dumps(ledger(evidence), indent=2, sort_keys=True) + "\\n").encode())', '    atomic_write(evidence / "checksums.json", b"{}\\n")'),
    case("post-scrub-token-reintroduction-gh", WORKFLOW, "          python scripts/cycle292_authority.py credentials", '          export GH_TOKEN=attacker\n          python scripts/cycle292_authority.py credentials', 1),
    case("authority-module-bytes-changed-no-bind", AUTHORITY, "from __future__ import annotations", "from __future__ import annotations\n# attacker-byte-change"),
    case("authority-subprocess-check-false", AUTHORITY, "            [\"git\", *args], check=True,", "            [\"git\", *args], check=False,"),
    case("finalizer-print-vs-fail", FINALIZER, '    return 0 if verdict == "PASS" else 1', '    print(verdict)\n    return 0'),
    case("dispatch-provenance-reassignment", AUTHORITY, "    context.validate()", '    context = DispatchContext(REPOSITORY, MAIN_REF, context.checkout_head, context.checkout_head, context.checkout_head, context.checkout_tree)\n    context.validate()', 1),
    case("candidate-provenance-reassignment", AUTHORITY, "    context.validate()", '    context = CandidateContext(context.resolved_head, context.resolved_head, context.tree)\n    context.validate()', 2),
    case("finalizer-early-success-on-failure", FINALIZER, '    if type(prior_status) is not str or prior_status not in {"success", "failure", "cancelled"}:', '    if prior_status != "success":\n        return 0\n    if type(prior_status) is not str or prior_status not in {"success", "failure", "cancelled"}:'),
    case("finalizer-verify-accepts-fail", FINALIZER, '    return final.get("verdict") == "PASS"', "    return True"),
    case("validator-module-ast-disabled", VALIDATOR, "            tree = ast.parse((root / relative).read_text(encoding=\"utf-8\"))", "            tree = ast.parse('pass')"),
    case("validator-module-binding-disabled", VALIDATOR, '    for relative in (AUTHORITY, FINALIZER):', "    for relative in ():"),
    case("workflow-finalizer-masked", WORKFLOW, "          python scripts/cycle292_finalize.py", "          python scripts/cycle292_finalize.py || true"),
    case("workflow-finalizer-omitted", WORKFLOW, "          python scripts/cycle292_finalize.py", "          echo skipped-finalizer"),
    case("workflow-failure-status-forced-success", WORKFLOW, '          PRIOR_JOB_STATUS: ${{ job.status }}', "          PRIOR_JOB_STATUS: success"),
    case("artifact-path-substituted", WORKFLOW, "          path: ${{ runner.temp }}/cycle292-evidence", "          path: /tmp/attacker-empty"),
]


def run_case(entry: dict[str, object]) -> dict[str, object]:
    with tempfile.TemporaryDirectory(prefix="cycle292-independent-") as td:
        root = Path(td)
        for rel in FILES:
            (root / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, root / rel)
        target = root / entry["target"]
        text = target.read_text(encoding="utf-8")
        old, new, count = entry["old"], entry["new"], entry["count"]
        attacked = text.replace(old, new, count)
        if attacked == text:
            raise AssertionError(f"mutation source missing: {entry['case']}")
        target.write_text(attacked, encoding="utf-8")
        env = os.environ.copy()
        env["PYTHONPATH"] = str(root)
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        val = subprocess.run(
            [sys.executable, str(root / VALIDATOR), str(root / WORKFLOW)],
            cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )
        tests = subprocess.run(
            [sys.executable, "-m", "unittest", "-q", "tests.test_cycle292_typed_dispatcher"],
            cwd=root, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        )
        accepted = val.returncode == 0 and tests.returncode == 0
        return {
            "case": entry["case"], "expected": "REJECT", "actual": "ACCEPT" if accepted else "REJECT",
            "validator_rc": val.returncode, "tests_rc": tests.returncode,
            "validator_tail": val.stdout.strip()[-500:], "tests_tail": tests.stdout.strip()[-500:],
        }


results = [run_case(item) for item in cases]
false_accepts = sum(item["actual"] == "ACCEPT" for item in results)
out = {
    "schema_version": 1,
    "source_head": "8187a1dc0b28f96456b864a5c00adb826c3e3a3a",
    "source_tree": "7486544a5f8bf37bac2eeff690cda994662064a0",
    "cases": len(results),
    "rejected": len(results) - false_accepts,
    "false_accepts": false_accepts,
    "false_rejects": 0,
    "results": results,
}
print(json.dumps(out, indent=2, sort_keys=True))
raise SystemExit(1 if false_accepts else 0)
