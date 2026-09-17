"""Independent Cycle 155 metrology perturbations for frozen PR #80.

This harness is intentionally separate from the implementer's matrices.  It
challenges exact schema-key boundaries, immutable identity fields, canonical
JSON framing, and valid-control determinism.
"""

from __future__ import annotations

from copy import deepcopy
from hashlib import sha256
import json
import subprocess
import sys

from src.council.artifact_manifest import (
    contract_v16_identity_fields,
    identity_entry,
    parse_canonical_json,
    root_preimage,
    root_sha256,
    verify_manifest_contract,
)


EXPECTED_HEAD = "69a5de2428ba87c999f55435b8ff8f6d9e5a7636"
EXPECTED_TREE = "a0445b2d9e7f4bc00d216308bbbafd32ac468be1"
EXPECTED_PARENT = "8e7383c3c2165bb95c2a6875733a00041e2bcc7c"


class TrapStr(str):
    callbacks = 0

    @classmethod
    def reset(cls) -> None:
        cls.callbacks = 0

    def _mark(self):
        type(self).callbacks += 1

    def __hash__(self):
        self._mark()
        return super().__hash__()

    def __eq__(self, other):
        self._mark()
        return super().__eq__(other)

    def __str__(self):
        self._mark()
        return super().__str__()

    def encode(self, *args, **kwargs):
        self._mark()
        return super().encode(*args, **kwargs)

    def casefold(self):
        self._mark()
        return super().casefold()


class TrapList(list):
    callbacks = 0

    def __iter__(self):
        type(self).callbacks += 1
        return super().__iter__()

    def __len__(self):
        type(self).callbacks += 1
        return super().__len__()

    def __bool__(self):
        type(self).callbacks += 1
        return super().__bool__()


class TrapDict(dict):
    callbacks = 0

    def __iter__(self):
        type(self).callbacks += 1
        return super().__iter__()

    def __len__(self):
        type(self).callbacks += 1
        return super().__len__()

    def __getitem__(self, key):
        type(self).callbacks += 1
        return super().__getitem__(key)


def git(*args: str) -> str:
    return subprocess.check_output(["git", *args], text=True).strip()


def make_manifest() -> dict[str, object]:
    payloads = [
        identity_entry("artifacts/a.txt", b"alpha\n"),
        identity_entry("artifacts/b.txt", b"beta\n"),
    ]
    changed = [
        {key: entry[key] for key in ("git_blob_sha1", "mode", "path")}
        for entry in payloads
    ]
    changed.append({
        "git_blob_sha1": "1" * 40,
        "mode": "100644",
        "path": "src/council/artifact_manifest.py",
    })
    changed.sort(key=lambda entry: entry["path"])
    payload_root, payload_bytes = root_sha256(payloads)
    changed_root, changed_bytes = root_sha256(changed)
    return {
        "artifact_payload_count": len(payloads),
        "artifact_payload_root_sha256": payload_root,
        "artifact_payloads": payloads,
        "changed_path_count": len(changed),
        "changed_path_root_preimage_bytes": changed_bytes,
        "changed_path_root_sha256": changed_root,
        "changed_paths": changed,
        "root_preimage_bytes": payload_bytes,
        **contract_v16_identity_fields("2" * 40, "3" * 40),
    }


def replace_key(record: dict[str, object], field: str) -> None:
    value = record.pop(field)
    record[TrapStr(field)] = value
    TrapStr.reset()


def canonical_bytes(value: object) -> bytes:
    return (json.dumps(
        value, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False
    ) + "\n").encode("utf-8")


def main() -> int:
    cases: list[dict[str, object]] = []

    def expect_reject(name: str, call, allowed=(TypeError, ValueError), callbacks=None):
        before = callbacks() if callbacks else 0
        try:
            call()
        except allowed as exc:
            after = callbacks() if callbacks else before
            cases.append({
                "name": name,
                "outcome": "expected_reject",
                "exception": type(exc).__name__,
                "callbacks": after - before,
            })
        except Exception as exc:  # noqa: BLE001 - counted as an untyped failure
            after = callbacks() if callbacks else before
            cases.append({
                "name": name,
                "outcome": "untyped_error",
                "exception": type(exc).__name__,
                "callbacks": after - before,
            })
        else:
            after = callbacks() if callbacks else before
            cases.append({
                "name": name,
                "outcome": "unsafe_accept",
                "exception": None,
                "callbacks": after - before,
            })

    def expect_accept(name: str, call, expected=None):
        try:
            value = call()
            match = expected is None or value == expected
            cases.append({
                "name": name,
                "outcome": "accepted" if match else "control_drift",
                "digest": sha256(repr(value).encode()).hexdigest(),
            })
        except Exception as exc:  # noqa: BLE001
            cases.append({
                "name": name,
                "outcome": "false_reject",
                "exception": type(exc).__name__,
            })

    control = make_manifest()
    control_result = verify_manifest_contract(deepcopy(control))
    expect_accept("valid_manifest", lambda: verify_manifest_contract(deepcopy(control)), control_result)
    expect_accept(
        "valid_payload_root",
        lambda: root_sha256(deepcopy(control["artifact_payloads"])),
        (control["artifact_payload_root_sha256"], control["root_preimage_bytes"]),
    )
    expect_accept(
        "valid_changed_root",
        lambda: root_sha256(deepcopy(control["changed_paths"])),
        (control["changed_path_root_sha256"], control["changed_path_root_preimage_bytes"]),
    )
    raw = canonical_bytes(control)
    expect_accept("canonical_json", lambda: parse_canonical_json(raw), control)

    # Every top-level schema key must reject before its subclass callbacks.
    for field in sorted(control):
        attack = deepcopy(control)
        replace_key(attack, field)
        expect_reject(
            f"top_key:{field}",
            lambda attack=attack: verify_manifest_contract(attack),
            callbacks=lambda: TrapStr.callbacks,
        )

    # Every payload key is challenged in the second entry so a one-pass
    # implementation cannot inspect the first entry before closing all keys.
    for field in sorted(control["artifact_payloads"][1]):
        attack_entries = deepcopy(control["artifact_payloads"])
        replace_key(attack_entries[1], field)
        for helper in (root_preimage, root_sha256):
            TrapStr.reset()
            expect_reject(
                f"payload_key:{field}:{helper.__name__}",
                lambda helper=helper, attack_entries=attack_entries: helper(attack_entries),
                callbacks=lambda: TrapStr.callbacks,
            )
        attack_manifest = deepcopy(control)
        replace_key(attack_manifest["artifact_payloads"][1], field)
        expect_reject(
            f"payload_key:{field}:manifest",
            lambda attack_manifest=attack_manifest: verify_manifest_contract(attack_manifest),
            callbacks=lambda: TrapStr.callbacks,
        )

    for field in sorted(control["changed_paths"][1]):
        attack_manifest = deepcopy(control)
        replace_key(attack_manifest["changed_paths"][1], field)
        expect_reject(
            f"changed_key:{field}:manifest",
            lambda attack_manifest=attack_manifest: verify_manifest_contract(attack_manifest),
            callbacks=lambda: TrapStr.callbacks,
        )

    TrapList.callbacks = 0
    expect_reject(
        "list_subclass_root",
        lambda: root_preimage(TrapList(deepcopy(control["artifact_payloads"]))),
        callbacks=lambda: TrapList.callbacks,
    )
    TrapDict.callbacks = 0
    expect_reject(
        "dict_subclass_manifest",
        lambda: verify_manifest_contract(TrapDict(deepcopy(control))),
        callbacks=lambda: TrapDict.callbacks,
    )

    # Typed missing/tampered evidence and immutable identity checks.
    for field in (
        "evidence_commit",
        "evidence_tree",
        "payload_commit",
        "payload_tree",
        "runtime_id",
        "authority_identity",
    ):
        attack = deepcopy(control)
        del attack[field]
        expect_reject(f"missing:{field}", lambda attack=attack: verify_manifest_contract(attack))

    tamper_values = {
        "authority_issued": True,
        "authority_identity": "CALLER_AUTHENTICATED",
        "evidence_commit": "4" * 40,
        "evidence_tree": "5" * 40,
        "payload_commit": "6" * 40,
        "payload_tree": "7" * 40,
        "runtime_id": "/caller/forged",
        "artifact_payload_count": 999,
        "changed_path_count": 999,
        "artifact_payload_root_sha256": "8" * 64,
        "changed_path_root_sha256": "9" * 64,
        "root_preimage_bytes": 999,
        "changed_path_root_preimage_bytes": 999,
    }
    for field, value in tamper_values.items():
        attack = deepcopy(control)
        attack[field] = value
        expect_reject(f"tamper:{field}", lambda attack=attack: verify_manifest_contract(attack))

    for field in sorted(control["artifact_payloads"][0]):
        attack = deepcopy(control)
        del attack["artifact_payloads"][0][field]
        expect_reject(f"missing_payload_field:{field}", lambda attack=attack: verify_manifest_contract(attack))

    for field in sorted(control["changed_paths"][0]):
        attack = deepcopy(control)
        del attack["changed_paths"][0][field]
        expect_reject(f"missing_changed_field:{field}", lambda attack=attack: verify_manifest_contract(attack))

    expect_reject("json_missing_lf", lambda: parse_canonical_json(raw[:-1]))
    expect_reject("json_extra_lf", lambda: parse_canonical_json(raw + b"\n"))
    expect_reject("json_noncanonical_spacing", lambda: parse_canonical_json(json.dumps(control).encode() + b"\n"))
    expect_reject("json_duplicate_key", lambda: parse_canonical_json(b'{"a":1,"a":2}\n'))
    expect_reject("json_nonfinite", lambda: parse_canonical_json(b'{"a":NaN}\n'))
    expect_reject("json_wrong_type", lambda: parse_canonical_json("{}\n"))

    head = git("rev-parse", "HEAD")
    tree = git("rev-parse", "HEAD^{tree}")
    parent = git("rev-parse", "HEAD^")
    identity_ok = (head, tree, parent) == (EXPECTED_HEAD, EXPECTED_TREE, EXPECTED_PARENT)
    unsafe = sum(case["outcome"] == "unsafe_accept" for case in cases)
    untyped = sum(case["outcome"] == "untyped_error" for case in cases)
    false_rejects = sum(case["outcome"] == "false_reject" for case in cases)
    control_drift = sum(case["outcome"] == "control_drift" for case in cases)
    callbacks = sum(int(case.get("callbacks", 0)) for case in cases)
    result = {
        "schema_version": "project-om.cycle155.contract-v18-independent-metrology.v1",
        "candidate": {"head": head, "tree": tree, "parent": parent},
        "identity_ok": identity_ok,
        "case_count": len(cases),
        "unexpected_accepts": unsafe,
        "premature_callbacks": callbacks,
        "untyped_errors": untyped,
        "false_rejects": false_rejects,
        "control_drift": control_drift,
        "cases": cases,
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if identity_ok and not any((unsafe, callbacks, untyped, false_rejects, control_drift)) else 1


if __name__ == "__main__":
    sys.exit(main())
