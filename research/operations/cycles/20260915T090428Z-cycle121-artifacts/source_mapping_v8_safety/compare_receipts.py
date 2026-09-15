from __future__ import annotations

import hashlib
import json
import pathlib


HERE = pathlib.Path(__file__).resolve().parent
left = json.loads((HERE / "fresh-safety-1.json").read_text(encoding="utf-8"))
right = json.loads((HERE / "fresh-safety-2.json").read_text(encoding="utf-8"))


def canonical(value: dict[str, object]) -> bytes:
    stable = {
        "schema_version": value["schema_version"],
        "target_head": value["target_head"],
        "target_tree": value["target_tree"],
        "execution_commit": value["execution_commit"],
        "manifest_blob": value["manifest_blob"],
        "environment": value["environment"],
        "counts": value["counts"],
        "rows": value["rows"],
    }
    return (json.dumps(stable, ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


left_canonical = canonical(left)
right_canonical = canonical(right)
(HERE / "fresh-canonical-1.json").write_bytes(left_canonical)
(HERE / "fresh-canonical-2.json").write_bytes(right_canonical)
summary = {
    "schema_version": "project-om.cycle121-pr50-safety-comparison.v1",
    "byte_identical": left_canonical == right_canonical,
    "canonical_bytes": len(left_canonical),
    "canonical_sha256": hashlib.sha256(left_canonical).hexdigest(),
    "counts_equal": left["counts"] == right["counts"],
    "rows_equal": left["rows"] == right["rows"],
}
(HERE / "fresh-comparison.json").write_text(json.dumps(summary, sort_keys=True, indent=2) + "\n", encoding="utf-8")
print(json.dumps(summary, sort_keys=True, separators=(",", ":")))
if not all((summary["byte_identical"], summary["counts_equal"], summary["rows_equal"])):
    raise SystemExit("fresh receipt drift")
