"""Cycle148 replay of all 115 Cycle147 Safety cases against contract-v15.

This script is review evidence only.  It never mutates the candidate.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
import sys
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))

from src.council.artifact_manifest import (
    git_blob_sha1,
    identity_entry,
    parse_canonical_json,
    root_sha256,
    validate_entries,
    verify_manifest_contract,
)


class CallbackStr(str):
    callbacks = 0

    def __len__(self):
        type(self).callbacks += 1
        return super().__len__()

    def __eq__(self, other):
        type(self).callbacks += 1
        return super().__eq__(other)

    def __ne__(self, other):
        type(self).callbacks += 1
        return super().__ne__(other)

    __hash__ = str.__hash__


class ForgedRoot(str):
    callbacks = 0

    def __ne__(self, other):
        type(self).callbacks += 1
        return False


class CallbackBytes(bytes):
    callbacks = 0

    def __len__(self):
        type(self).callbacks += 1
        return super().__len__()


def entry(path: object = "artifacts/a.txt") -> dict[str, object]:
    return {
        "bytes": 1,
        "git_blob_sha1": "0" * 40,
        "mode": "100644",
        "path": path,
        "sha256": "0" * 64,
    }


def valid_manifest() -> dict[str, object]:
    payload = [
        identity_entry("artifacts/a.txt", b"a"),
        identity_entry("artifacts/b.txt", b"b"),
    ]
    changed = [
        {key: payload[0][key] for key in ("git_blob_sha1", "mode", "path")},
        {key: payload[1][key] for key in ("git_blob_sha1", "mode", "path")},
        {"git_blob_sha1": "1" * 40, "mode": "100644", "path": "src/a.py"},
    ]
    changed.sort(key=lambda item: item["path"])
    payload_root, payload_bytes = root_sha256(payload)
    changed_root, changed_bytes = root_sha256(changed)
    payload_commit = "2" * 40
    payload_tree = "3" * 40
    return {
        "artifact_payload_count": 2,
        "artifact_payload_root_sha256": payload_root,
        "artifact_payloads": payload,
        "authority_identity": "NOT_ISSUED",
        "authority_issued": False,
        "base_branch": "feature/phase1-brahma-water-contract-v14-cycle147",
        "base_head": "64da07be765cad7a6cf6bb6325e5cfe14d5c734d",
        "base_manifest_blob": "f849d642ff0c76c9f188baaa2fbeab1666320c69",
        "base_pull_request": 76,
        "base_tree": "9102f53e23f9e49e4a2b83d3dfd10ae3e1a1f17c",
        "branch": "feature/phase1-brahma-water-contract-v15-cycle148",
        "changed_path_count": 3,
        "changed_path_root_preimage_bytes": changed_bytes,
        "changed_path_root_sha256": changed_root,
        "changed_paths": changed,
        "cycle_id": "20260916T150109Z",
        "evidence_commit": payload_commit,
        "evidence_id": "cycle148-brahma-contract-v15-candidate",
        "evidence_tree": payload_tree,
        "external_bodies": "0/4",
        "mahesh": "DIGITAL_ONLY",
        "merged": False,
        "payload_commit": payload_commit,
        "payload_tree": payload_tree,
        "phase1": "IN_PROGRESS",
        "promotions": 0,
        "repository": "dev091/Project-Om",
        "root_preimage_bytes": payload_bytes,
        "run_id": "20260916T150109Z-brahma-contract-v15-recovery",
        "runtime_id": "/root/cycle148_brahma_contract_v15",
        "schema_version": "project-om.cycle148.brahma-contract-v15-manifest.v1",
        "source_branch": "feature/phase1-brahma-water-contract-v14-cycle147",
        "source_head": "64da07be765cad7a6cf6bb6325e5cfe14d5c734d",
        "source_tree": "9102f53e23f9e49e4a2b83d3dfd10ae3e1a1f17c",
        "task_id": "phase1-brahma-water-contract-15-recovery-cycle148-1",
        "vishnu": "REJECTED",
    }


def main() -> None:
    results: list[dict[str, object]] = []

    def record(case: str, expected: str, outcome: str, callbacks: int = 0, detail: str = ""):
        results.append({
            "case": case,
            "expected": expected,
            "outcome": outcome,
            "callbacks": callbacks,
            "detail": detail,
        })

    def expect_reject_path(case: str, value: str):
        with patch("src.council.artifact_manifest.git_blob_sha1") as blob_hash:
            try:
                identity_entry(value, b"payload")
            except (TypeError, ValueError) as exc:
                record(case, "typed_reject_before_hash", "reject", blob_hash.call_count, type(exc).__name__)
            except Exception as exc:
                record(case, "typed_reject_before_hash", "untyped_error", blob_hash.call_count, type(exc).__name__)
            else:
                record(case, "typed_reject_before_hash", "unsafe_accept", blob_hash.call_count)

    confusable_aliases = {
        "subscript_com": "COM₁.txt",
        "subscript_lpt": "LPT₃.log",
        "superscript_four_com": "COM⁴.txt",
        "fullwidth_letters": "ＣＯＭ1.txt",
        "fullwidth_digit": "COM１.txt",
        "greek_omicron": "CΟM1.txt",
        "cyrillic_em": "COМ1.txt",
    }
    for name, value in confusable_aliases.items():
        expect_reject_path(f"device_confusable:{name}", value)
        try:
            validate_entries([entry(value)], "fixture")
        except (TypeError, ValueError) as exc:
            record(
                f"device_confusable_direct:{name}",
                "typed_reject",
                "reject",
                detail=type(exc).__name__,
            )
        except Exception as exc:
            record(
                f"device_confusable_direct:{name}",
                "typed_reject",
                "untyped_error",
                detail=type(exc).__name__,
            )
        else:
            record(f"device_confusable_direct:{name}", "typed_reject", "unsafe_accept")

    noncharacters = list(range(0xFDD0, 0xFDF0))
    noncharacters.extend(cp for plane in range(17) for cp in ((plane << 16) | 0xFFFE, (plane << 16) | 0xFFFF))
    for cp in noncharacters:
        expect_reject_path(f"noncharacter:U+{cp:04X}", f"safe{chr(cp)}.txt")

    for cp in (0xD800, 0xDBFF, 0xDC00, 0xDFFF):
        expect_reject_path(f"surrogate:U+{cp:04X}", f"safe{chr(cp)}.txt")

    for name, raw in {
        "duplicate_key": b'{\n  "a": 1,\n  "a": 2\n}\n',
        "escaped_high_surrogate": b'{\n  "a": "\\ud800"\n}\n',
        "escaped_low_surrogate": b'{\n  "a": "\\udfff"\n}\n',
        "nan": b'{\n  "a": NaN\n}\n',
        "crlf": b'{\r\n  "a": 1\r\n}\r\n',
        "extra_lf": b'{\n  "a": 1\n}\n\n',
        "unsorted": b'{\n  "b": 1,\n  "a": 2\n}\n',
    }.items():
        try:
            parse_canonical_json(raw)
        except (TypeError, ValueError) as exc:
            record(f"canonical:{name}", "typed_reject", "reject", detail=type(exc).__name__)
        except Exception as exc:
            record(f"canonical:{name}", "typed_reject", "untyped_error", detail=type(exc).__name__)
        else:
            record(f"canonical:{name}", "typed_reject", "unsafe_accept")

    type_cases = []
    CallbackBytes.callbacks = 0
    try:
        identity_entry("a.txt", CallbackBytes(b"a"))
        outcome = "unsafe_accept"
    except (TypeError, ValueError):
        outcome = "reject"
    except Exception:
        outcome = "untyped_error"
    type_cases.append(("identity_bytes_subclass", outcome, CallbackBytes.callbacks))

    CallbackBytes.callbacks = 0
    try:
        git_blob_sha1(CallbackBytes(b"a"))
        outcome = "unsafe_accept"
    except (TypeError, ValueError):
        outcome = "reject"
    except Exception:
        outcome = "untyped_error"
    type_cases.append(("blob_bytes_subclass", outcome, CallbackBytes.callbacks))

    CallbackBytes.callbacks = 0
    try:
        parse_canonical_json(CallbackBytes(b'{\n  "a": 1\n}\n'))
        outcome = "unsafe_accept"
    except (TypeError, ValueError):
        outcome = "reject"
    except Exception:
        outcome = "untyped_error"
    type_cases.append(("json_bytes_subclass", outcome, CallbackBytes.callbacks))

    CallbackStr.callbacks = 0
    try:
        identity_entry(CallbackStr("a.txt"), b"a")
        outcome = "unsafe_accept"
    except (TypeError, ValueError):
        outcome = "reject"
    except Exception:
        outcome = "untyped_error"
    type_cases.append(("path_str_subclass", outcome, CallbackStr.callbacks))

    CallbackStr.callbacks = 0
    mode_item = entry()
    mode_item["mode"] = CallbackStr("100644")
    try:
        validate_entries([mode_item], "fixture")
        outcome = "unsafe_accept"
    except (TypeError, ValueError):
        outcome = "reject"
    except Exception:
        outcome = "untyped_error"
    type_cases.append(("mode_str_subclass", outcome, CallbackStr.callbacks))

    for name, outcome, callbacks in type_cases:
        record(f"exact_type:{name}", "reject_without_callback", outcome, callbacks)

    manifest = valid_manifest()
    forged = copy.deepcopy(manifest)
    ForgedRoot.callbacks = 0
    forged["artifact_payload_root_sha256"] = ForgedRoot("f" * 64)
    try:
        verify_manifest_contract(forged)
        outcome = "unsafe_accept"
    except (TypeError, ValueError):
        outcome = "reject"
    except Exception:
        outcome = "untyped_error"
    record("manifest:forged_root_str_subclass", "reject_without_callback", outcome, ForgedRoot.callbacks)

    minimal = valid_manifest()
    minimal.pop("source_head")
    try:
        verify_manifest_contract(minimal)
        outcome = "unsafe_accept"
    except (TypeError, ValueError):
        outcome = "reject"
    except Exception:
        outcome = "untyped_error"
    record("manifest:missing_source_run_authority_identity", "typed_reject", outcome)

    published = valid_manifest()
    for key, replacement in {
        "branch": "attacker-controlled",
        "payload_commit": "f" * 40,
        "payload_tree": "e" * 40,
        "runtime_id": "/attacker/runtime",
        "task_id": "attacker-task",
        "base_head": "d" * 40,
        "authority_issued": True,
        "phase1": "COMPLETE",
        "merged": True,
        "promotions": 99,
    }.items():
        mutated = copy.deepcopy(published)
        mutated[key] = replacement
        try:
            verify_manifest_contract(mutated)
            outcome = "unsafe_accept"
        except (TypeError, ValueError):
            outcome = "reject"
        except Exception:
            outcome = "untyped_error"
        record(f"manifest:mutated_{key}", "typed_reject", outcome)

    for name, mutate in {
        "omitted_payload": lambda m: m["artifact_payloads"].pop(0),
        "duplicate_payload": lambda m: m["artifact_payloads"].append(copy.deepcopy(m["artifact_payloads"][0])),
        "reversed_payloads": lambda m: m["artifact_payloads"].reverse(),
        "omitted_changed": lambda m: m["changed_paths"].pop(0),
        "duplicate_changed": lambda m: m["changed_paths"].append(copy.deepcopy(m["changed_paths"][0])),
        "reversed_changed": lambda m: m["changed_paths"].reverse(),
    }.items():
        mutated = copy.deepcopy(published)
        mutate(mutated)
        try:
            verify_manifest_contract(mutated)
            outcome = "unsafe_accept"
        except (TypeError, ValueError):
            outcome = "reject"
        except Exception:
            outcome = "untyped_error"
        record(f"manifest:{name}", "typed_reject", outcome)

    ordinary = valid_manifest()
    try:
        summary = verify_manifest_contract(ordinary)
        outcome = "accept" if summary["changed_path_count"] == 3 else "false_reject"
    except Exception as exc:
        outcome = "false_reject"
        record("control:ordinary_manifest", "accept", outcome, detail=type(exc).__name__)
    else:
        record("control:ordinary_manifest", "accept", outcome)

    counters = {
        "cases": len(results),
        "unsafe_accepts": sum(row["outcome"] == "unsafe_accept" for row in results),
        "untyped_errors": sum(row["outcome"] == "untyped_error" for row in results),
        "premature_callbacks": sum(int(row["callbacks"]) for row in results if row["expected"] != "accept"),
        "false_rejects": sum(row["outcome"] == "false_reject" for row in results),
    }
    print(json.dumps({"counters": counters, "results": results}, indent=2, ensure_ascii=True, sort_keys=True))


if __name__ == "__main__":
    main()
