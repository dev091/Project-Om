"""Independent Cycle 154 adversarial matrix for frozen PR #79.

This is evidence code, not a proposed source change. It exercises the exact
contract-v17 module and records unsafe accepts, callbacks before typed rejection,
untyped errors, and valid-control drift.
"""

from __future__ import annotations

import copy
from dataclasses import dataclass
import json
from typing import Callable

from src.council.artifact_manifest import (
    contract_v16_identity_fields,
    identity_entry,
    root_preimage,
    root_sha256,
    validate_entries,
    verify_manifest_contract,
)


class CallbackMapping:
    callbacks = 0

    def keys(self):
        type(self).callbacks += 1
        return ("bytes", "git_blob_sha1", "mode", "path", "sha256")

    def __getitem__(self, key):
        type(self).callbacks += 1
        return payload()[key]


class CallbackPairs:
    callbacks = 0

    def __iter__(self):
        type(self).callbacks += 1
        return iter(payload().items())


class CallbackDict(dict):
    callbacks = 0

    def __iter__(self):
        type(self).callbacks += 1
        return super().__iter__()

    def keys(self):
        type(self).callbacks += 1
        return super().keys()

    def __getitem__(self, key):
        type(self).callbacks += 1
        return super().__getitem__(key)


class CallbackList(list):
    callbacks = 0

    def __iter__(self):
        type(self).callbacks += 1
        return super().__iter__()

    def __bool__(self):
        type(self).callbacks += 1
        return super().__bool__()

    def __len__(self):
        type(self).callbacks += 1
        return super().__len__()


class CallbackIterable:
    callbacks = 0

    def __iter__(self):
        type(self).callbacks += 1
        return iter([payload()])


class CallbackStr(str):
    callbacks = 0

    def _mark(self):
        type(self).callbacks += 1

    def __hash__(self):
        self._mark()
        return super().__hash__()

    def __eq__(self, other):
        self._mark()
        return super().__eq__(other)

    def __len__(self):
        self._mark()
        return super().__len__()

    def __iter__(self):
        self._mark()
        return super().__iter__()

    def __str__(self):
        self._mark()
        return super().__str__()

    def encode(self, *args, **kwargs):
        self._mark()
        return super().encode(*args, **kwargs)

    def casefold(self):
        self._mark()
        return super().casefold()

    def endswith(self, *args, **kwargs):
        self._mark()
        return super().endswith(*args, **kwargs)


@dataclass
class Case:
    name: str
    function: Callable[[], object]
    expect: str
    trackers: tuple[type, ...] = ()


def payload(path: str = "artifacts/a.txt") -> dict[str, object]:
    return {
        "bytes": 1,
        "git_blob_sha1": "1" * 40,
        "mode": "100644",
        "path": path,
        "sha256": "2" * 64,
    }


def changed(path: str = "artifacts/a.txt") -> dict[str, object]:
    return {
        "git_blob_sha1": "1" * 40,
        "mode": "100644",
        "path": path,
    }


def valid_manifest() -> dict[str, object]:
    payloads = [identity_entry("artifacts/a.txt", b"a")]
    changed_paths = [
        {key: payloads[0][key] for key in ("git_blob_sha1", "mode", "path")},
        {"git_blob_sha1": "1" * 40, "mode": "100644", "path": "src/a.py"},
    ]
    changed_paths.sort(key=lambda item: item["path"])
    payload_root, payload_bytes = root_sha256(payloads)
    changed_root, changed_bytes = root_sha256(changed_paths)
    return {
        "artifact_payload_count": 1,
        "artifact_payload_root_sha256": payload_root,
        "artifact_payloads": payloads,
        "changed_path_count": 2,
        "changed_path_root_preimage_bytes": changed_bytes,
        "changed_path_root_sha256": changed_root,
        "changed_paths": changed_paths,
        "root_preimage_bytes": payload_bytes,
        **contract_v16_identity_fields("2" * 40, "3" * 40),
    }


def with_subclass_key(record: dict[str, object], field: str) -> dict[str, object]:
    value = record.pop(field)
    record[CallbackStr(field)] = value
    # Dictionary construction necessarily hashes the supplied key. The review
    # measures callbacks made by the contract under test, not attacker setup.
    CallbackStr.callbacks = 0
    return record


def with_value(field: str, value: object) -> dict[str, object]:
    record = payload()
    record[field] = value
    return record


def manifest_with_key_subclass() -> dict[str, object]:
    return with_subclass_key(valid_manifest(), "schema_version")


def manifest_with_nested_key_subclass(field: str) -> dict[str, object]:
    manifest = valid_manifest()
    with_subclass_key(manifest[field][0], "path")
    return manifest


def manifest_with_value_subclass(field: str) -> dict[str, object]:
    manifest = valid_manifest()
    manifest[field] = CallbackStr(str(manifest[field]))
    return manifest


def cases() -> list[Case]:
    result: list[Case] = []
    for function in (root_preimage, root_sha256):
        prefix = function.__name__
        for name, argument, error in (
            ("cycle152_mapping", [CallbackMapping()], "reject"),
            ("cycle152_pairs", [CallbackPairs()], "reject"),
            ("nested_dict_subclass", [CallbackDict(payload())], "reject"),
            ("outer_list_subclass", CallbackList([payload()]), "reject"),
            ("caller_iterable", CallbackIterable(), "reject"),
        ):
            trackers = tuple(
                cls for cls in (
                    CallbackMapping, CallbackPairs, CallbackDict,
                    CallbackList, CallbackIterable,
                ) if isinstance(argument, cls)
                or (type(argument) is list and argument and isinstance(argument[0], cls))
            )
            result.append(Case(f"{prefix}.{name}", lambda f=function, a=argument: f(a), error, trackers))
        result.extend([
            Case(f"{prefix}.empty", lambda f=function: f([]), "reject"),
            Case(f"{prefix}.mixed_payload_first", lambda f=function: f([payload(), changed("src/b.py")]), "reject"),
            Case(f"{prefix}.mixed_changed_first", lambda f=function: f([changed(), payload("src/b.py")]), "reject"),
            Case(f"{prefix}.missing_schema", lambda f=function: f([{k: v for k, v in payload().items() if k != "mode"}]), "reject"),
            Case(f"{prefix}.extra_schema", lambda f=function: f([{**payload(), "extra": 1}]), "reject"),
            Case(f"{prefix}.subclass_schema_key", lambda f=function: f([with_subclass_key(payload(), "path")]), "reject", (CallbackStr,)),
            Case(f"{prefix}.subclass_path_value", lambda f=function: f([with_value("path", CallbackStr("artifacts/a.txt"))]), "reject", (CallbackStr,)),
            Case(f"{prefix}.subclass_mode_value", lambda f=function: f([with_value("mode", CallbackStr("100644"))]), "reject", (CallbackStr,)),
            Case(f"{prefix}.valid_payload", lambda f=function: f([identity_entry("artifacts/a.txt", b"a")]), "accept"),
            Case(f"{prefix}.valid_changed", lambda f=function: f([changed()]), "accept"),
        ])

    result.extend([
        Case("validate_entries.mapping", lambda: validate_entries([CallbackMapping()], "x"), "reject", (CallbackMapping,)),
        Case("validate_entries.pairs", lambda: validate_entries([CallbackPairs()], "x"), "reject", (CallbackPairs,)),
        Case("manifest.top_dict_subclass", lambda: verify_manifest_contract(CallbackDict(valid_manifest())), "reject", (CallbackDict,)),
        Case("manifest.payload_list_subclass", lambda: verify_manifest_contract({**valid_manifest(), "artifact_payloads": CallbackList(valid_manifest()["artifact_payloads"])}), "reject", (CallbackList,)),
        Case("manifest.changed_list_subclass", lambda: verify_manifest_contract({**valid_manifest(), "changed_paths": CallbackList(valid_manifest()["changed_paths"])}), "reject", (CallbackList,)),
        Case("manifest.top_schema_key_subclass", lambda: verify_manifest_contract(manifest_with_key_subclass()), "reject", (CallbackStr,)),
        Case("manifest.payload_key_subclass", lambda: verify_manifest_contract(manifest_with_nested_key_subclass("artifact_payloads")), "reject", (CallbackStr,)),
        Case("manifest.changed_key_subclass", lambda: verify_manifest_contract(manifest_with_nested_key_subclass("changed_paths")), "reject", (CallbackStr,)),
        Case("manifest.schema_value_subclass", lambda: verify_manifest_contract(manifest_with_value_subclass("schema_version")), "reject", (CallbackStr,)),
        Case("manifest.empty_payloads", lambda: verify_manifest_contract({**valid_manifest(), "artifact_payloads": []}), "reject"),
        Case("manifest.valid_control", lambda: verify_manifest_contract(copy.deepcopy(valid_manifest())), "accept"),
    ])

    invalid_paths = (
        "C\u041eM1.txt", "\u0421OM1.txt", "CO\u039c1.txt", "\u03f9OM1.txt",
        "C\u0555M1.txt", "L\u0420\u04221.txt", "L\u03a1T1.txt", "\u13deOM1.txt",
        "\uff23\uff2f\uff2d\uff11.txt", "artifacts/cafe\u0301.txt", "artifacts/a\u200b.txt",
        "artifacts/\ud800.txt", "artifacts/\ufdd0.txt", "artifacts/../x", ".GIT/config",
        "artifacts/a?.txt", "artifacts/a\x00.txt",
    )
    for index, path in enumerate(invalid_paths):
        result.append(Case(f"path.invalid.{index}", lambda p=path: identity_entry(p, b"x"), "reject"))
    result.extend([
        Case("path.valid_unicode_nfc", lambda: identity_entry("artifacts/caf\u00e9.txt", b"x"), "accept"),
        Case("path.valid_ascii", lambda: identity_entry("artifacts/safe-file_1.txt", b"x"), "accept"),
    ])
    return result


def main() -> None:
    rows = []
    for case in cases():
        for tracker in case.trackers:
            tracker.callbacks = 0
        accepted = False
        error_type = None
        error_text = None
        try:
            case.function()
            accepted = True
        except (TypeError, ValueError) as exc:
            error_type = type(exc).__name__
            error_text = str(exc)
        except Exception as exc:  # surfaced as an untyped contract failure below
            error_type = type(exc).__name__
            error_text = str(exc)
        callbacks = sum(tracker.callbacks for tracker in case.trackers)
        unsafe_accept = case.expect == "reject" and accepted
        false_reject = case.expect == "accept" and not accepted
        untyped_error = error_type is not None and error_type not in {"TypeError", "ValueError"}
        rows.append({
            "name": case.name,
            "expect": case.expect,
            "accepted": accepted,
            "error_type": error_type,
            "error_text": error_text,
            "callbacks": callbacks,
            "unsafe_accept": unsafe_accept,
            "premature_callback": callbacks > 0,
            "false_reject": false_reject,
            "untyped_error": untyped_error,
        })
    summary = {
        "cases": len(rows),
        "unsafe_accepts": sum(row["unsafe_accept"] for row in rows),
        "premature_callbacks": sum(row["premature_callback"] for row in rows),
        "callback_count": sum(row["callbacks"] for row in rows),
        "untyped_errors": sum(row["untyped_error"] for row in rows),
        "false_rejects": sum(row["false_reject"] for row in rows),
        "valid_accepts": sum(row["expect"] == "accept" and row["accepted"] for row in rows),
    }
    print(json.dumps({"summary": summary, "results": rows}, indent=2, ensure_ascii=True, sort_keys=True))


if __name__ == "__main__":
    main()
