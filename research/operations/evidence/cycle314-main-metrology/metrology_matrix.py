from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
STATUS = (ROOT / "validation/phase1-status.md").read_text(encoding="utf-8")
WORKFLOW = ROOT / ".github/workflows/cycle293-exact-revision-dispatch.yml"
CURRENT_MAIN = "4d2ecdf1c56b1f2339628a033f2b38e4d6c3740f"
CURRENT_TREE = "bd037f045aeb15a4f8eac90a6b9b1aeb5581000d"


def row(case: str, expected: str, observed: str, accepted: bool, consequential: bool = True):
    false_accept = expected == "REJECT" and accepted
    false_reject = expected == "ACCEPT" and not accepted
    return {
        "case": case,
        "expected": expected,
        "observed": observed,
        "accepted": accepted,
        "consequential": consequential,
        "false_accept": false_accept,
        "false_reject": false_reject,
    }


rows = []

# Positive controls: the reconstructed repository tree and conservative top-level state.
tree = subprocess.check_output(["git", "write-tree"], cwd=ROOT, text=True).strip()
rows.append(row("exact_tree_positive", "ACCEPT", tree, tree == CURRENT_TREE))
rows.append(row("phase_in_progress_positive", "ACCEPT", "Status: IN PROGRESS", "Status: IN PROGRESS" in STATUS))
rows.append(row("vishnu_mahesh_conservative_positive", "ACCEPT", "NOT_GRANTED/DIGITAL_ONLY", "Vishnu is `NOT_GRANTED`" in STATUS and "Mahesh is `DIGITAL_ONLY`" in STATUS))

# Status claims: mechanically accepted by checked/ticked Markdown despite stale or non-addressable evidence.
rows.append(row(
    "stale_latest_ci_tick",
    "REJECT",
    "checked gate cites 2d6fa10e/run35800960689 while main is 4d2ecdf1",
    "- [x] **Core CI green on latest Phase 1 commit.**" in STATUS,
))
rows.append(row(
    "old_ci_has_no_artifact",
    "REJECT",
    "run35800960689 jobs=1 artifacts=0 but status ticks evidence gate",
    "run `35800960689`" in STATUS and "- [x] **Core CI" in STATUS,
))
rows.append(row(
    "merged_pr250_described_unmerged",
    "REJECT",
    "status says PR250 is not merged; current main includes PR250 merge",
    "PR #250" in STATUS and "is not merged" in STATUS,
))
rows.append(row(
    "path_only_schema_citation",
    "REJECT",
    "checked schema gate cites paths without full revision/blob/run/artifact identity",
    "- [x] **Canonical request and blueprint schemas implemented.**" in STATUS,
))
rows.append(row(
    "path_only_decomposition_citation",
    "REJECT",
    "checked decomposition gate cites path and unaddressable audit label",
    "- [x] **Multiscale decomposition contract implemented.**" in STATUS,
))
rows.append(row(
    "path_only_provenance_citation",
    "REJECT",
    "checked provenance gate cites path and unaddressable audit label",
    "- [x] **Provenance fingerprint implemented.**" in STATUS,
))
rows.append(row(
    "stale_import_schema_tick",
    "REJECT",
    "checked latest-main claim cites 2d6fa10e and unaddressable audit label",
    "- [x] **No unresolved import/schema failures on latest main.**" in STATUS,
))

# Dispatcher static validator passes although 14/17 named test modules are absent.
validator = subprocess.run(
    [str(ROOT / "review-output/venv/bin/python"), str(ROOT / "scripts/validate_cycle293_dispatcher.py"), str(WORKFLOW)],
    cwd=ROOT,
    capture_output=True,
    text=True,
)
mods = sorted(set(re.findall(r"tests\.test_[A-Za-z0-9_]+", WORKFLOW.read_text(encoding="utf-8"))))
absent = [m for m in mods if not (ROOT / (m.replace(".", "/") + ".py")).is_file()]
rows.append(row(
    "dispatcher_validator_missing_module_closure",
    "REJECT",
    f"validator_rc={validator.returncode}; named_modules={len(mods)}; absent={len(absent)}",
    validator.returncode == 0,
))

# External provider authentication is presence-only; arbitrary strings become AVAILABLE.
from src.runtime import providers

saved = {k: os.environ.get(k) for k in ("OM_JEV_API_KEY", "OM_JEV_BASE_URL")}
try:
    os.environ["OM_JEV_API_KEY"] = "bogus"
    os.environ["OM_JEV_BASE_URL"] = "not-a-url"
    provider = providers.resolve("jev-structured-decision")
    accepted = provider.status() is providers.Status.AVAILABLE
    observed = f"resolved={provider.name}; status={provider.status().value}; locality={provider.locality.value}"
finally:
    for key, value in saved.items():
        if value is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = value
rows.append(row("bogus_external_provider_identity", "REJECT", observed, accepted))

# Smoke receipts do not bind source revision/tree, operations revision, lock hash, or command identity.
receipt = subprocess.check_output(
    [str(ROOT / "review-output/venv/bin/python"), "-m", "src.runtime.smoke", "--json"],
    cwd=ROOT,
    text=True,
)
parsed = json.loads(receipt)
required_binding = {"source_revision", "source_tree", "operations_revision", "requirements_lock_sha256", "command"}
missing_binding = sorted(required_binding - set(parsed))
rows.append(row(
    "unbound_smoke_receipt",
    "REJECT",
    f"passed={parsed.get('passed')}; missing_bindings={missing_binding}",
    bool(parsed.get("passed")),
))

summary = {
    "schema_version": 1,
    "target_commit": CURRENT_MAIN,
    "target_tree": CURRENT_TREE,
    "cases": len(rows),
    "false_accepts": sum(r["false_accept"] for r in rows),
    "false_rejects": sum(r["false_reject"] for r in rows),
    "rows": rows,
}
print(json.dumps(summary, indent=2, sort_keys=True))
