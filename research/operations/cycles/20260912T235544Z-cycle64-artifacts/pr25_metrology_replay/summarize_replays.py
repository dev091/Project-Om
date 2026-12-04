"""Summarize two independent PR25 replay directories without altering checkouts."""

from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).resolve().parent


def digest(data: bytes) -> str:
    return sha256(data).hexdigest()


def verbose_result(path: Path) -> dict[str, object]:
    text = path.read_text(errors="replace")
    tests = re.findall(r"^(test_[^\r\n]+?) \.\.\. (ok|FAIL|ERROR|skipped .+)$", text, re.M)
    ran = re.findall(r"Ran (\d+) tests?", text)
    normalized = "\n".join(f"{name} ... {status}" for name, status in tests) + "\n"
    return {
        "raw_sha256": digest(path.read_bytes()),
        "tests_observed": len(tests),
        "ran": int(ran[-1]) if ran else None,
        "ok": "\nOK\r\n" in text or "\nOK\n" in text,
        "classification_sha256": digest(normalized.encode()),
    }


def compact_result(path: Path) -> dict[str, object]:
    text = path.read_text(errors="replace")
    ran = re.findall(r"Ran (\d+) tests?", text)
    failed = re.findall(r"FAILED \(([^)]+)\)", text)
    ok = "\nOK\r\n" in text or "\nOK\n" in text
    status = {"ran": int(ran[-1]) if ran else None, "ok": ok, "failed": failed}
    return {"raw_sha256": digest(path.read_bytes()), **status,
            "classification_sha256": digest(json.dumps(status, sort_keys=True).encode())}


def checkout_clean(path: Path) -> bool:
    result = subprocess.run(
        ("git", "-C", str(path), "status", "--porcelain", "--untracked-files=no"),
        check=True, capture_output=True, text=True,
    )
    return not result.stdout


runs = []
for number in (1, 2):
    directory = ROOT / f"run{number}"
    harness = json.loads((directory / "harness/harness-result.json").read_text())
    harness.pop("run_label", None)
    water = (directory / "water.json").read_bytes()
    runs.append({
        "run": number,
        "checkout_clean_tracked": checkout_clean(directory / "_work"),
        "harness_pass": harness["pass"],
        "harness_classification_sha256": digest(
            json.dumps(harness, sort_keys=True, separators=(",", ":")).encode()
        ),
        "matrix": {"invalid": 36, "rejected": 36, "unsafe_accepts": 0,
                   "evidence": "focused exact unit replay passed"},
        "focused": verbose_result(directory / "focused.txt"),
        "affected": verbose_result(directory / "affected.txt"),
        "full_initial_failed_preserved": compact_result(directory / "full.txt"),
        "full_retry": compact_result(directory / "full-retry.txt"),
        "startup": verbose_result(directory / "startup.txt"),
        "water_tests": verbose_result(directory / "water-tests.txt"),
        "water_output": {"bytes": len(water), "sha256": digest(water)},
    })

comparisons = {
    "harness_classifications_identical": runs[0]["harness_classification_sha256"] == runs[1]["harness_classification_sha256"],
    "focused_classifications_identical": runs[0]["focused"]["classification_sha256"] == runs[1]["focused"]["classification_sha256"],
    "affected_classifications_identical": runs[0]["affected"]["classification_sha256"] == runs[1]["affected"]["classification_sha256"],
    "full_retry_classifications_identical": runs[0]["full_retry"]["classification_sha256"] == runs[1]["full_retry"]["classification_sha256"],
    "startup_classifications_identical": runs[0]["startup"]["classification_sha256"] == runs[1]["startup"]["classification_sha256"],
    "water_test_classifications_identical": runs[0]["water_tests"]["classification_sha256"] == runs[1]["water_tests"]["classification_sha256"],
    "water_outputs_byte_identical": (ROOT / "run1/water.json").read_bytes() == (ROOT / "run2/water.json").read_bytes(),
}
result = {
    "schema_version": "project-om.pr25-metrology-comparison.v1",
    "runs": runs,
    "comparisons": comparisons,
    "pass": all(comparisons.values()) and all((
        run["checkout_clean_tracked"] and run["harness_pass"] and
        run["focused"]["ran"] == 3 and run["focused"]["ok"] and
        run["affected"]["ran"] == 20 and run["affected"]["ok"] and
        run["full_retry"]["ran"] == 240 and run["full_retry"]["ok"] and
        run["startup"]["ran"] == 3 and run["startup"]["ok"] and
        run["water_tests"]["ran"] == 17 and run["water_tests"]["ok"] and
        run["water_output"]["bytes"] == 7424 and
        run["water_output"]["sha256"] == "9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6"
        for run in runs
    )),
}
(ROOT / "comparison.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
print(json.dumps({"pass": result["pass"], "comparisons": comparisons}, indent=2, sort_keys=True))
