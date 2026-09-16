"""Independent Cycle 154 metrology perturbations for frozen PR #79.

This script is reviewer-owned and intentionally separate from candidate tests.
It probes the exact-container boundary, callback timing, typed failure behavior,
and deterministic roots.  A nonzero exit indicates an unsafe accept, premature
callback, untyped exception, or valid-control drift.
"""

from __future__ import annotations

import json
from hashlib import sha256
from pathlib import Path
import sys

from src.council.artifact_manifest import identity_entry, root_preimage, root_sha256


class CallbackMapping:
    callbacks = 0

    def keys(self):
        type(self).callbacks += 1
        return ("bytes", "git_blob_sha1", "mode", "path", "sha256")

    def __getitem__(self, key):
        type(self).callbacks += 1
        return PAYLOAD[key]


class CallbackPairs:
    callbacks = 0

    def __iter__(self):
        type(self).callbacks += 1
        return iter(PAYLOAD.items())


class CallbackDict(dict):
    callbacks = 0

    def __iter__(self):
        type(self).callbacks += 1
        return super().__iter__()

    def keys(self):
        type(self).callbacks += 1
        return super().keys()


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


class CallbackStr(str):
    callbacks = 0

    def __hash__(self):
        type(self).callbacks += 1
        return super().__hash__()

    def __eq__(self, other):
        type(self).callbacks += 1
        return super().__eq__(other)

    def __str__(self):
        type(self).callbacks += 1
        return super().__str__()


class CallbackInt(int):
    callbacks = 0

    def __lt__(self, other):
        type(self).callbacks += 1
        return super().__lt__(other)


PAYLOAD = {
    "bytes": 1,
    "git_blob_sha1": "1" * 40,
    "mode": "100644",
    "path": "artifacts/a.txt",
    "sha256": "2" * 64,
}


def tracked_count(value: object) -> int:
    tracked = value[0] if type(value) is list and value else value
    return getattr(type(tracked), "callbacks", 0)


def reset_tracked(value: object) -> None:
    tracked = value[0] if type(value) is list and value else value
    if hasattr(type(tracked), "callbacks"):
        type(tracked).callbacks = 0


def run(output: Path) -> int:
    rows: list[dict[str, object]] = []
    functions = (root_preimage, root_sha256)

    reject_cases: list[tuple[str, object, tuple[type[BaseException], ...]]] = [
        ("outer-list-subclass", CallbackList([dict(PAYLOAD)]), (ValueError,)),
        ("outer-tuple", (dict(PAYLOAD),), (ValueError,)),
        ("outer-mapping", CallbackMapping(), (ValueError,)),
        ("outer-pairs", CallbackPairs(), (ValueError,)),
        ("nested-dict-subclass", [CallbackDict(PAYLOAD)], (TypeError,)),
        ("nested-mapping", [CallbackMapping()], (TypeError,)),
        ("nested-pairs", [CallbackPairs()], (TypeError,)),
        ("nested-tuple-pairs", [tuple(PAYLOAD.items())], (TypeError,)),
        ("nested-int", [1], (TypeError,)),
        ("nested-none", [None], (TypeError,)),
        ("second-dict-subclass", [dict(PAYLOAD), CallbackDict(PAYLOAD)], (TypeError,)),
        ("second-mapping", [dict(PAYLOAD), CallbackMapping()], (TypeError,)),
        ("empty", [], (ValueError,)),
    ]

    for function in functions:
        for name, argument, expected in reject_cases:
            reset_tracked(argument)
            accepted = False
            typed = False
            error = None
            try:
                function(argument)  # type: ignore[arg-type]
                accepted = True
            except expected as exc:
                typed = True
                error = type(exc).__name__
            except Exception as exc:  # reviewer records unexpected exception types
                error = type(exc).__name__
            rows.append({
                "case": f"{function.__name__}:{name}",
                "expected": "typed-reject-before-callback",
                "accepted": accepted,
                "typed_reject": typed,
                "callbacks": tracked_count(argument),
                "error": error,
            })

    scalar_cases = {
        "path-str-subclass": {**PAYLOAD, "path": CallbackStr(PAYLOAD["path"])},
        "mode-str-subclass": {**PAYLOAD, "mode": CallbackStr(PAYLOAD["mode"])},
        "bytes-int-subclass": {**PAYLOAD, "bytes": CallbackInt(1)},
        "sha256-str-subclass": {**PAYLOAD, "sha256": CallbackStr(PAYLOAD["sha256"])},
        "blob-str-subclass": {**PAYLOAD, "git_blob_sha1": CallbackStr(PAYLOAD["git_blob_sha1"])},
    }
    for function in functions:
        for name, entry in scalar_cases.items():
            tracked = next(value for value in entry.values() if type(value) in (CallbackStr, CallbackInt))
            type(tracked).callbacks = 0
            accepted = False
            typed = False
            error = None
            try:
                function([entry])
                accepted = True
            except (TypeError, ValueError) as exc:
                typed = True
                error = type(exc).__name__
            except Exception as exc:
                error = type(exc).__name__
            rows.append({
                "case": f"{function.__name__}:{name}",
                "expected": "typed-reject-before-callback",
                "accepted": accepted,
                "typed_reject": typed,
                "callbacks": type(tracked).callbacks,
                "error": error,
            })

    # Fresh schema-key attack: the container itself is an exact built-in dict,
    # but caller-controlled key subclasses must not be accepted or dispatched.
    for function in functions:
        keys = [CallbackStr(key) for key in PAYLOAD]
        entry = dict(zip(keys, PAYLOAD.values()))
        CallbackStr.callbacks = 0
        accepted = False
        error = None
        try:
            function([entry])
            accepted = True
        except Exception as exc:
            error = type(exc).__name__
        rows.append({
            "case": f"{function.__name__}:schema-key-str-subclasses",
            "expected": "typed-reject-before-callback",
            "accepted": accepted,
            "typed_reject": not accepted and error in {"TypeError", "ValueError"},
            "callbacks": CallbackStr.callbacks,
            "error": error,
        })

    payload = [identity_entry("artifacts/a.txt", b"a"), identity_entry("artifacts/b.txt", b"bb")]
    changed = [{"git_blob_sha1": "3" * 40, "mode": "100644", "path": "artifacts/a.txt"}]
    controls = []
    for name, entries in (("payload", payload), ("changed", changed)):
        expected = b"".join(
            (json.dumps(entry, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
            for entry in entries
        )
        preimage = root_preimage(entries)
        root, size = root_sha256(entries)
        controls.append({
            "case": name,
            "preimage_exact": preimage == expected,
            "root_exact": root == sha256(expected).hexdigest(),
            "size_exact": size == len(expected),
            "root": root,
            "bytes": size,
        })

    unsafe_accepts = sum(bool(row["accepted"]) for row in rows)
    premature_callbacks = sum(int(row["callbacks"] != 0) for row in rows)
    untyped_errors = sum(
        not bool(row["accepted"]) and not bool(row["typed_reject"])
        for row in rows
    )
    control_drift = sum(
        not all(bool(control[key]) for key in ("preimage_exact", "root_exact", "size_exact"))
        for control in controls
    )
    result = {
        "schema_version": "project-om.cycle154.contract-v17.metrology-perturbations.v1",
        "target_commit": "8e7383c3c2165bb95c2a6875733a00041e2bcc7c",
        "target_tree": "096670ab9a5345d1a3a6371eb109a59f800facd6",
        "cases": len(rows),
        "unsafe_accepts": unsafe_accepts,
        "premature_callbacks": premature_callbacks,
        "untyped_errors": untyped_errors,
        "control_drift": control_drift,
        "rows": rows,
        "controls": controls,
    }
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({key: result[key] for key in (
        "cases", "unsafe_accepts", "premature_callbacks", "untyped_errors", "control_drift"
    )}, sort_keys=True))
    return 1 if unsafe_accepts or premature_callbacks or untyped_errors or control_drift else 0


if __name__ == "__main__":
    raise SystemExit(run(Path(sys.argv[1])))
