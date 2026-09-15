from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib
import random
import re
import subprocess
import sys


ROOT = pathlib.Path(__file__).resolve().parents[5]
TARGET_DIR = ROOT / "research/operations/cycles/20260915T155556Z-cycle128-artifacts/source_mapping_v15"
TARGET = TARGET_DIR / "evidence_root.py"
MANIFEST = TARGET_DIR / "artifact-manifest.json"
ACCOUNTING = ROOT / "research/operations/cycles/20260915T103425Z-cycle123-artifacts/source_mapping_v10/acceptance_accounting.py"


def load(name: str, path: pathlib.Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


root = load("cycle128_pr57_evidence_root", TARGET)
accounting = load("cycle123_acceptance_accounting", ACCOUNTING)


class StrSubclass(str):
    pass


class IntSubclass(int):
    pass


class DictSubclass(dict):
    pass


class ListSubclass(list):
    pass


class HostileKey:
    def __init__(self, equal_to: str):
        self.equal_to = equal_to
        self.hash_calls = 0
        self.eq_calls = 0

    def __hash__(self):
        self.hash_calls += 1
        return hash(self.equal_to)

    def __eq__(self, other):
        self.eq_calls += 1
        raise RuntimeError("hostile equality invoked")


def typed_error(call, expected: str) -> bool:
    try:
        call()
    except root.EvidenceRootError as exc:
        return str(exc) == expected
    except Exception:
        return False
    return False


def git_blob_sha1(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def main(receipt_path: str) -> int:
    manifest_raw = MANIFEST.read_bytes()
    manifest = json.loads(manifest_raw)
    entries = manifest["entries"]

    identity_rows = []
    for entry in entries:
        raw = (ROOT / entry["path"]).read_bytes()
        identity_rows.append({
            "path": entry["path"],
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "git_blob_sha1": git_blob_sha1(raw),
            "match": (
                len(raw) == entry["bytes"]
                and hashlib.sha256(raw).hexdigest() == entry["sha256"]
                and git_blob_sha1(raw) == entry["git_blob_sha1"]
            ),
        })

    independently_sorted = sorted(entries, key=lambda entry: entry["path"].encode("utf-8"))
    independent_preimage = b"".join(
        (
            json.dumps(entry, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":"), allow_nan=False)
            + "\n"
        ).encode("utf-8", "strict")
        for entry in independently_sorted
    )
    root_value = hashlib.sha256(independent_preimage).hexdigest()
    published_preimage = (TARGET_DIR / "payload-preimage.txt").read_bytes()

    permutation_mismatches = 0
    rng = random.Random(20260915155556)
    for _ in range(256):
        permutation = list(entries)
        rng.shuffle(permutation)
        if root.canonical_preimage(permutation) != independent_preimage:
            permutation_mismatches += 1

    reversed_entries = list(reversed(independently_sorted))
    reverse_input_canonical = root.canonical_preimage(reversed_entries)
    reversed_lines = b"".join(reversed(independent_preimage.splitlines(keepends=True)))
    compact_without_lf = independent_preimage[:-1]
    crlf_framed = independent_preimage.replace(b"\n", b"\r\n")
    pretty_framed = b"".join(
        (json.dumps(entry, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")
        for entry in independently_sorted
    )
    framing_negatives = {
        "manual_reverse_line_order_changes_root": hashlib.sha256(reversed_lines).hexdigest() != root_value,
        "missing_final_lf_changes_root": hashlib.sha256(compact_without_lf).hexdigest() != root_value,
        "crlf_changes_root": hashlib.sha256(crlf_framed).hexdigest() != root_value,
        "pretty_json_changes_root": hashlib.sha256(pretty_framed).hexdigest() != root_value,
        "reverse_input_is_resorted": reverse_input_canonical == independent_preimage,
    }

    sample = root.entry_for("fresh/alpha.txt", b"alpha")
    typed_checks = []
    for value in (b"x", StrSubclass("x"), None, False):
        typed_checks.append(typed_error(lambda value=value: root.entry_for(value, b"x"), "PATH_STRING_REQUIRED"))
    for value in (bytearray(b"x"), memoryview(b"x"), "x", None):
        typed_checks.append(typed_error(lambda value=value: root.entry_for("x", value), "PAYLOAD_BYTES_REQUIRED"))
    for value in (True, 1.0, IntSubclass(1), "1", None):
        candidate = dict(sample)
        candidate["bytes"] = value
        typed_checks.append(typed_error(lambda candidate=candidate: root.canonical_line(candidate), "BYTE_COUNT_INTEGER_REQUIRED"))
    for key in ("path", "sha256", "git_blob_sha1"):
        candidate = dict(sample)
        candidate[key] = StrSubclass(candidate[key])
        expected = {
            "path": "PATH_STRING_REQUIRED",
            "sha256": "SHA256_LOWER_HEX_REQUIRED",
            "git_blob_sha1": "GIT_SHA1_LOWER_HEX_REQUIRED",
        }[key]
        typed_checks.append(typed_error(lambda candidate=candidate: root.canonical_line(candidate), expected))
    typed_checks.append(typed_error(lambda: root.canonical_preimage(ListSubclass([sample])), "ENTRIES_LIST_REQUIRED"))
    typed_checks.append(typed_error(lambda: root.canonical_preimage([DictSubclass(sample)]), "ENTRY_DICT_REQUIRED"))

    hostile_checks = []
    for replaced in ("bytes", "git_blob_sha1", "path", "sha256"):
        hostile = HostileKey(replaced)
        candidate = {hostile: sample[replaced]}
        candidate.update({key: value for key, value in sample.items() if key != replaced})
        hostile.hash_calls = hostile.eq_calls = 0
        ok = typed_error(lambda candidate=candidate: root.canonical_line(candidate), "ENTRY_KEY_STRING_REQUIRED")
        hostile_checks.append(ok and hostile.hash_calls == 0 and hostile.eq_calls == 0)

    original_normalize = root.unicodedata.normalize
    original_path = root.pathlib.PurePosixPath
    callbacks = []
    root.unicodedata.normalize = lambda *args: callbacks.append("normalize")
    root.pathlib.PurePosixPath = lambda *args: callbacks.append("pathlib")
    callback_checks = []
    callback_values = (
        ("/fresh", "REPOSITORY_RELATIVE_PATH_REQUIRED"),
        ("fresh\\file", "REPOSITORY_RELATIVE_PATH_REQUIRED"),
        ("fresh//file", "REPOSITORY_RELATIVE_PATH_REQUIRED"),
        ("fresh/./file", "REPOSITORY_RELATIVE_PATH_REQUIRED"),
        ("fresh/../file", "REPOSITORY_RELATIVE_PATH_REQUIRED"),
        ("fresh/", "REPOSITORY_RELATIVE_PATH_REQUIRED"),
        ("fresh\x00file", "PATH_CONTROL_CHARACTER_FORBIDDEN"),
        ("fresh\u2060file", "PATH_FORMAT_CONTROL_FORBIDDEN"),
        ("fresh\U000E0001file", "PATH_FORMAT_CONTROL_FORBIDDEN"),
    )
    try:
        for value, expected in callback_values:
            callbacks.clear()
            callback_checks.append(
                typed_error(lambda value=value: root.entry_for(value, b"x"), expected)
                and callbacks == []
            )
    finally:
        root.unicodedata.normalize = original_normalize
        root.pathlib.PurePosixPath = original_path

    components = accounting.expected_components()
    frozen_total = accounting.assert_expected_total(components, accounting.expected_total())
    repository_run = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-q"],
        cwd=ROOT,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    match = re.search(rb"Ran ([0-9]+) tests", repository_run.stdout)
    if repository_run.returncode != 0 or match is None:
        raise SystemExit("repository discovery/count replay failed")
    discovered_repository_tests = int(match.group(1))
    actual_component_executions = (
        components["corrected_pr49_total"]
        + components["unicode_focus_cases"] * components["unicode_focus_repetitions"]
        + components["frozen_safety_cases"] * components["frozen_safety_repetitions"]
        + (discovered_repository_tests - components["historical_repository_gate_cases"])
        * components["repository_gate_repetitions"]
        + components["remediation_focus_cases"] * components["remediation_focus_repetitions"]
    )
    frozen_observed = frozen_total + 18 * 2 + 325 * 2
    actual_observed = actual_component_executions + 18 * 2 + 325 * 2

    receipt = {
        "schema": "project-om.cycle128.pr57-metrology-probe.v1",
        "target": {
            "head": "32f9acc6dcaff0cb848fc7e28f4b3b1bcc7cd4ac",
            "tree": "45d87346493ef80c62ebe0fb33aafc67415e0748",
            "manifest_blob": "d5b2c22136bc5adee009edec2d3323675b5c189e",
        },
        "identity": {
            "entries": len(entries),
            "matches": sum(row["match"] for row in identity_rows),
            "mismatches": sum(not row["match"] for row in identity_rows),
            "manifest_git_blob_sha1": git_blob_sha1(manifest_raw),
            "rows": identity_rows,
        },
        "canonical": {
            "preimage_bytes": len(independent_preimage),
            "root_sha256": root_value,
            "published_preimage_match": published_preimage == independent_preimage,
            "permutations": 256,
            "permutation_mismatches": permutation_mismatches,
            "framing_negatives": framing_negatives,
        },
        "fresh_boundary": {
            "typed_checks": len(typed_checks),
            "typed_mismatches": sum(not value for value in typed_checks),
            "hostile_key_checks": len(hostile_checks),
            "hostile_key_mismatches": sum(not value for value in hostile_checks),
            "callback_order_checks": len(callback_checks),
            "callback_order_mismatches": sum(not value for value in callback_checks),
            "unexpected_callbacks": len(callbacks),
        },
        "accounting": {
            "frozen_declared_repository_gate_cases": components["current_repository_gate_cases"],
            "discovered_repository_gate_cases": discovered_repository_tests,
            "frozen_declared_component_executions": frozen_total,
            "recomputed_actual_component_executions": actual_component_executions,
            "component_count_mismatch": actual_component_executions - frozen_total,
            "frozen_declared_observed_assertions": frozen_observed,
            "recomputed_actual_observed_assertions": actual_observed,
            "observed_assertion_count_mismatch": actual_observed - frozen_observed,
        },
        "verdict": "REJECT_COUNT_DOCUMENTATION_MISMATCH",
    }
    raw = (json.dumps(receipt, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    pathlib.Path(receipt_path).write_bytes(raw)
    print(raw.decode("utf-8"), end="")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: metrology_probe.py RECEIPT")
    raise SystemExit(main(sys.argv[1]))
