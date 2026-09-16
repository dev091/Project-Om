from __future__ import annotations

import copy
import json

from src.council.artifact_manifest import (
    identity_entry,
    root_preimage,
    validate_entries,
    verify_manifest_contract,
)
from tests.test_artifact_manifest_contract_v15 import bound_manifest


class CallbackList(list):
    callbacks = 0

    def __iter__(self):
        type(self).callbacks += 1
        return super().__iter__()


class CallbackDict(dict):
    callbacks = 0

    def __iter__(self):
        type(self).callbacks += 1
        return super().__iter__()

    def keys(self):
        type(self).callbacks += 1
        return super().keys()


class CallbackIterable:
    callbacks = 0

    def __iter__(self):
        type(self).callbacks += 1
        return iter([identity_entry("artifacts/z.txt", b"z")])


def classify(call):
    try:
        call()
        return "unsafe_accept"
    except (TypeError, ValueError):
        return "reject"
    except Exception as exc:
        return "untyped_error:" + type(exc).__name__


def main() -> None:
    rows = []

    def record(name, expected, outcome, callbacks=0):
        rows.append({
            "name": name,
            "expected": expected,
            "outcome": outcome,
            "callbacks": callbacks,
        })

    # Holdouts use confusables absent from the Cycle147 matrix: Cyrillic O/Es,
    # Greek Mu/lunate sigma, Armenian Oh and Cyrillic Er/Te in COM/LPT names.
    confusable_names = [
        "C\u041eM1.txt",      # Cyrillic O
        "\u0421OM1.txt",     # Cyrillic Es for C
        "CO\u039c1.txt",     # Greek Mu for M
        "\u03f9OM1.txt",     # Greek lunate sigma for C
        "C\u0555M1.txt",     # Armenian Oh for O
        "L\u0420\u04221.txt",# Cyrillic Er/Te for PT
        "L\u03a1T1.txt",     # Greek Rho for P
        "\u13deOM1.txt",     # Cherokee Tle, C-like glyph
    ]
    for path in confusable_names:
        outcome = classify(lambda path=path: identity_entry(path, b"x"))
        record("confusable:" + path.encode("unicode_escape").decode(), "reject_before_hash", outcome)

    # Exact-container holdouts: scalar types are closed, but caller-owned list
    # and dict subclasses must also be rejected before iteration/key callbacks.
    for field in ("artifact_payloads", "changed_paths"):
        manifest = bound_manifest()
        CallbackList.callbacks = 0
        manifest[field] = CallbackList(manifest[field])
        outcome = classify(lambda manifest=manifest: verify_manifest_contract(manifest))
        record("container_subclass:" + field, "reject_without_callback", outcome, CallbackList.callbacks)

    for field in ("artifact_payloads", "changed_paths"):
        manifest = bound_manifest()
        CallbackDict.callbacks = 0
        manifest[field][0] = CallbackDict(manifest[field][0])
        outcome = classify(lambda manifest=manifest: verify_manifest_contract(manifest))
        record("entry_subclass:" + field, "reject_without_callback", outcome, CallbackDict.callbacks)

    CallbackIterable.callbacks = 0
    outcome = classify(lambda: root_preimage(CallbackIterable()))
    record("root_preimage:caller_iterable", "reject_without_callback", outcome, CallbackIterable.callbacks)

    # Fresh mutation order checks exercise nested sets, rather than the bound
    # scalar mutations already covered by the implementer matrix.
    for name, mutate in {
        "payload_changed_mode_drift": lambda m: m["changed_paths"][0].update(mode="100755"),
        "payload_changed_blob_drift": lambda m: m["changed_paths"][0].update(git_blob_sha1="f" * 40),
        "portable_case_collision": lambda m: m["changed_paths"].append({
            "path": "ARTIFACTS/A.TXT", "mode": "100644", "git_blob_sha1": "f" * 40,
        }),
        "root_preimage_bool": lambda m: m.update(root_preimage_bytes=True),
        "changed_preimage_float": lambda m: m.update(changed_path_root_preimage_bytes=1.0),
        "base_pr_bool": lambda m: m.update(base_pull_request=True),
    }.items():
        manifest = bound_manifest()
        mutate(manifest)
        if name == "portable_case_collision":
            manifest["changed_paths"].sort(key=lambda item: item["path"])
        outcome = classify(lambda manifest=manifest: verify_manifest_contract(manifest))
        record("mutation:" + name, "typed_reject", outcome)

    control = classify(lambda: verify_manifest_contract(copy.deepcopy(bound_manifest())))
    record("control:ordinary_manifest", "accept", "accept" if control == "unsafe_accept" else "false_reject")

    counters = {
        "cases": len(rows),
        "unsafe_accepts": sum(r["outcome"] == "unsafe_accept" and r["expected"] != "accept" for r in rows),
        "untyped_errors": sum(r["outcome"].startswith("untyped_error") for r in rows),
        "premature_callbacks": sum(r["callbacks"] for r in rows if r["expected"] != "accept"),
        "false_rejects": sum(r["outcome"] == "false_reject" for r in rows),
    }
    print(json.dumps({"counters": counters, "results": rows}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

