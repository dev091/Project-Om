"""Independent Cycle147 metrology probe for the frozen PR76 manifest."""

from __future__ import annotations

from copy import deepcopy
from hashlib import sha1, sha256
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[5]
MANIFEST = (
    ROOT
    / "research/operations/cycles/20260916T140333Z-cycle147-artifacts"
    / "brahma_contract_v14/artifact-manifest.json"
)


def no_duplicates(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key: {key}")
        result[key] = value
    return result


def blob_sha(data: bytes) -> str:
    return sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()


def root(entries: list[dict[str, object]]) -> tuple[str, int]:
    preimage = b"".join(
        (json.dumps(entry, sort_keys=True, separators=(",", ":")) + "\n").encode()
        for entry in entries
    )
    return sha256(preimage).hexdigest(), len(preimage)


def main() -> None:
    raw = MANIFEST.read_bytes()
    document = json.loads(raw, object_pairs_hook=no_duplicates)
    canonical = (
        json.dumps(document, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False)
        + "\n"
    ).encode()
    assert raw == canonical

    payloads = document["artifact_payloads"]
    changed = document["changed_paths"]
    assert len(payloads) == document["artifact_payload_count"] == 50
    assert len(changed) == document["changed_path_count"] == 52
    assert [row["path"] for row in payloads] == sorted(row["path"] for row in payloads)
    assert [row["path"] for row in changed] == sorted(row["path"] for row in changed)
    assert len({row["path"] for row in payloads}) == 50
    assert len({row["path"] for row in changed}) == 52

    mismatches: list[str] = []
    for row in payloads:
        data = (ROOT / row["path"]).read_bytes()
        observed = {
            "bytes": len(data),
            "git_blob_sha1": blob_sha(data),
            "mode": "100644",
            "path": row["path"],
            "sha256": sha256(data).hexdigest(),
        }
        if observed != row:
            mismatches.append(row["path"])
    assert not mismatches

    payload_root, payload_bytes = root(payloads)
    changed_root, changed_bytes = root(changed)
    assert payload_root == document["artifact_payload_root_sha256"]
    assert payload_bytes == document["root_preimage_bytes"]
    assert changed_root == document["changed_path_root_sha256"]
    assert changed_bytes == document["changed_path_root_preimage_bytes"]

    changed_by_path = {row["path"]: row for row in changed}
    for row in payloads:
        assert changed_by_path[row["path"]] == {
            "git_blob_sha1": row["git_blob_sha1"],
            "mode": row["mode"],
            "path": row["path"],
        }

    perturbations: dict[str, bool] = {}
    missing = deepcopy(payloads)
    missing.pop(0)
    perturbations["missing_detected"] = (
        len(missing) != document["artifact_payload_count"]
        and root(missing)[0] != document["artifact_payload_root_sha256"]
    )
    extra = deepcopy(payloads)
    extra.append(deepcopy(extra[-1]))
    perturbations["extra_detected"] = (
        len(extra) != document["artifact_payload_count"]
        and len({row["path"] for row in extra}) != len(extra)
        and root(extra)[0] != document["artifact_payload_root_sha256"]
    )
    reversed_rows = list(reversed(deepcopy(payloads)))
    perturbations["reorder_detected"] = (
        [row["path"] for row in reversed_rows]
        != sorted(row["path"] for row in reversed_rows)
        and root(reversed_rows)[0] != document["artifact_payload_root_sha256"]
    )
    assert all(perturbations.values())

    print(
        json.dumps(
            {
                "canonical_json": True,
                "changed_path_count": len(changed),
                "changed_path_root_preimage_bytes": changed_bytes,
                "changed_path_root_sha256": changed_root,
                "identity_mismatches": len(mismatches),
                "payload_count": len(payloads),
                "payload_root_preimage_bytes": payload_bytes,
                "payload_root_sha256": payload_root,
                "perturbations": perturbations,
                "raw_nul_git_framing": True,
                "real_lf_root_framing": True,
                "verdict": "PASS",
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
