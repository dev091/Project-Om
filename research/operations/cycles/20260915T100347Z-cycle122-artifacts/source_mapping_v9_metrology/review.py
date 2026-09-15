from __future__ import annotations

import copy
import hashlib
import json
import os
import pathlib
import sys


ROOT = pathlib.Path.cwd()
HERE = ROOT / "research/operations/cycles/20260915T090428Z-cycle121-artifacts/source_mapping_v9"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))

import acceptance_accounting as accounting  # noqa: E402
from src.council.source_mapping import validate_mapping  # noqa: E402


MAPPING = (HERE / "shared-key-mapping.v9.json").read_bytes()
UPSTREAM = ROOT / "research/operations/cycles/20260914T215606Z-cycle111-artifacts/source_mapping"
WATER = (UPSTREAM / "water-reference.snapshot.json").read_bytes()
ENVELOPE = (
    ROOT
    / "research/operations/cycles/20260914T024049Z-cycle93-artifacts/archive_free_remediation/envelope.json"
).read_bytes()
RIGHTS = (UPSTREAM / "source-rights-ledger.snapshot.json").read_bytes()


fd_before = len(os.listdir("/proc/self/fd"))
accepted_checks = 0
typed_mismatch_rejections = 0
untyped_errors = 0


for _ in range(1000):
    decision = validate_mapping(
        MAPPING,
        water_reference_raw=WATER,
        envelope_raw=ENVELOPE,
        rights_raw=RIGHTS,
    )
    assert (
        decision.accepted_mappings,
        decision.publisher_authenticated_first_acquisitions,
        decision.publisher_authenticated_second_acquisitions,
        decision.source_bodies_authenticated,
        decision.raw_bodies_published,
        decision.phase1,
    ) == (4, 0, 0, 0, 0, "IN_PROGRESS")
    assert accounting.assert_expected_total(
        copy.deepcopy(accounting.EXPECTED_COMPONENTS), 3276
    ) == 3276
    accepted_checks += 2


def expect_typed_rejection(function) -> None:
    global typed_mismatch_rejections, untyped_errors
    try:
        function()
    except accounting.AccountingError:
        typed_mismatch_rejections += 1
    except Exception:
        untyped_errors += 1
    else:
        raise AssertionError("unexpected accounting acceptance")


for component in accounting.EXPECTED_COMPONENTS:
    for delta in (-1, 1):
        changed = copy.deepcopy(accounting.EXPECTED_COMPONENTS)
        changed[component] += delta
        expect_typed_rejection(
            lambda changed=changed: accounting.assert_expected_total(changed, 3276)
        )

for declared in (3272, 3275, 3277, -1, 0, 2**4096):
    expect_typed_rejection(
        lambda declared=declared: accounting.assert_expected_total(
            copy.deepcopy(accounting.EXPECTED_COMPONENTS), declared
        )
    )


class IntSubclass(int):
    pass


for declared in (True, 3276.0, "3276", None, IntSubclass(3276)):
    expect_typed_rejection(
        lambda declared=declared: accounting.assert_expected_total(
            copy.deepcopy(accounting.EXPECTED_COMPONENTS), declared
        )
    )

for component in accounting.EXPECTED_COMPONENTS:
    for value in (True, 1.0, "1", None, IntSubclass(1)):
        changed = copy.deepcopy(accounting.EXPECTED_COMPONENTS)
        changed[component] = value
        expect_typed_rejection(
            lambda changed=changed: accounting.derive_successful_executions(changed)
        )

for component in accounting.EXPECTED_COMPONENTS:
    changed = {
        name: value
        for name, value in accounting.EXPECTED_COMPONENTS.items()
        if name != component
    }
    expect_typed_rejection(
        lambda changed=changed: accounting.derive_successful_executions(changed)
    )

changed = {**accounting.EXPECTED_COMPONENTS, "extra": 1}
expect_typed_rejection(lambda: accounting.derive_successful_executions(changed))


class DictSubclass(dict):
    pass


expect_typed_rejection(
    lambda: accounting.derive_successful_executions(
        DictSubclass(accounting.EXPECTED_COMPONENTS)
    )
)

reversed_components = dict(reversed(list(accounting.EXPECTED_COMPONENTS.items())))
assert accounting.assert_expected_total(reversed_components, 3276) == 3276
accepted_checks += 1

derived = 2714 + 19 * 2 + 260 * 2 + (65 - 63) * 2
assert derived == 3276

receipt = {
    "schema": "project-om.cycle122-mapping-v9-metrology-fresh.v1",
    "target": "847662b2566b86ebc450f1748d8f63a6ce75743c",
    "independent_arithmetic": "2714 + 19*2 + 260*2 + (65-63)*2 = 3276",
    "derived": derived,
    "accepted_checks": accepted_checks,
    "typed_mismatch_rejections": typed_mismatch_rejections,
    "untyped_errors": untyped_errors,
    "fd_delta": len(os.listdir("/proc/self/fd")) - fd_before,
    "mapping_authority": {
        "accepted_mappings": 4,
        "authenticated_first": 0,
        "authenticated_second": 0,
        "authenticated_bodies": 0,
        "raw_bodies": 0,
        "phase1": "IN_PROGRESS",
    },
}
encoded = (json.dumps(receipt, sort_keys=True, separators=(",", ":")) + "\n").encode()
print(encoded.decode().strip())
print("receipt_sha256=" + hashlib.sha256(encoded).hexdigest())
