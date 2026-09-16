from __future__ import annotations

import copy
import hashlib
import json

from test_manifest_verifier_v5 import VerifierV5Tests, V


def execute() -> list[dict[str, str]]:
    fixture = VerifierV5Tests("test_positive_repository_backed_verification")
    fixture.setUp()
    try:
        raw = fixture.raw
        doc = fixture.doc
        root = fixture.root

        def encode(value):
            return fixture.encode(value)

        def reroot(value):
            return fixture.reroot(value)

        cases: list[tuple[str, object, object]] = [
            ("missing_terminal_lf", raw[:-1], root),
            ("extra_terminal_lf", raw + b"\n", root),
            ("leading_whitespace", b" " + raw, root),
            ("trailing_space", raw + b" ", root),
        ]
        value = copy.deepcopy(doc); value["payloads"].reverse()
        cases.append(("unsorted_payload_order", reroot(value), root))
        value = copy.deepcopy(doc); value["payloads"].append(copy.deepcopy(value["payloads"][0]))
        cases.append(("duplicate_payload_path", reroot(value), root))
        value = copy.deepcopy(doc); value["payloads"] = value["payloads"][:1]
        cases.append(("omitted_repository_payload", reroot(value), root))
        cases.append(("caller_mapping_authority", raw, {"fake": ("0" * 40, b"fake")}))
        for field, bad in (
            ("payload_tree", "0" * 40),
            ("payload_commit", "0" * 40),
            ("rejected_parent_commit", "0" * 40),
            ("root_algorithm", "wrong"),
            ("manifest_published_last", False),
        ):
            value = copy.deepcopy(doc); value[field] = bad
            cases.append(("lineage_" + field, encode(value), root))
        value = copy.deepcopy(doc); value["gate_boundaries"]["phase1"] = "COMPLETE"
        cases.append(("lineage_phase1", encode(value), root))
        value = copy.deepcopy(doc); value["extra"] = "forbidden"
        cases.append(("extra_top_level_key", encode(value), root))
        duplicate = raw.replace(b"{\n", b'{\n  "schema_version": "wrong",\n', 1)
        cases.append(("duplicate_json_key", duplicate, root))
        value = copy.deepcopy(doc); value["payload_count"] = True; value["payloads"][0]["bytes"] = True
        cases.append(("bool_count_and_bytes", encode(value), root))
        for name, path in (
            ("path_traversal", "../escape"),
            ("absolute_path", "/absolute"),
            ("unicode_format_path", "a\u202elog"),
        ):
            value = copy.deepcopy(doc); value["payloads"][0]["path"] = path
            cases.append((name, reroot(value), root))
        cases.append(("malformed_repository_none", raw, None))
        cases.append(("malformed_repository_mapping", raw, {}))
        nonfinite = raw.replace(b'"payload_count": 2', b'"payload_count": NaN')
        cases.append(("nonstandard_nan", nonfinite, root))

        assert len(cases) == 23
        results = []
        for name, candidate, authority in cases:
            try:
                V.verify_manifest(candidate, authority)
            except V.ManifestError as exc:
                results.append({"name": name, "outcome": "TYPED_REJECT", "code": str(exc)})
            except Exception as exc:
                results.append({"name": name, "outcome": "UNTYPED_ERROR", "code": type(exc).__name__})
            else:
                results.append({"name": name, "outcome": "UNSAFE_ACCEPT", "code": ""})
        return results
    finally:
        fixture.tearDown()


if __name__ == "__main__":
    print(json.dumps(execute(), indent=2, sort_keys=True))
