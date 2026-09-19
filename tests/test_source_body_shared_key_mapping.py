from __future__ import annotations

import copy
import hashlib
import json
import pathlib
import unittest

from src.council.source_mapping import MappingAuthorityError, git_blob_sha1, validate_mapping


ROOT = pathlib.Path(__file__).resolve().parents[1]
HERE = ROOT / "research/operations/cycles/20260914T215606Z-cycle111-artifacts/source_mapping"
V9 = ROOT / "research/operations/cycles/20260915T090428Z-cycle121-artifacts/source_mapping_v9"
MAPPING = (V9 / "shared-key-mapping.v9.json").read_bytes()
WATER = (HERE / "water-reference.snapshot.json").read_bytes()
ENVELOPE = (ROOT / "research/operations/cycles/20260914T024049Z-cycle93-artifacts/archive_free_remediation/envelope.json").read_bytes()
RIGHTS = (HERE / "source-rights-ledger.snapshot.json").read_bytes()


def encoded(value: dict) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


class SourceMappingTests(unittest.TestCase):
    def validate(self, mapping=MAPPING, water=WATER, envelope=ENVELOPE, rights=RIGHTS):
        return validate_mapping(
            mapping,
            water_reference_raw=water,
            envelope_raw=envelope,
            rights_raw=rights,
        )

    def rejected(self, mapping=MAPPING, water=WATER, envelope=ENVELOPE, rights=RIGHTS):
        with self.assertRaises(MappingAuthorityError):
            self.validate(mapping, water, envelope, rights)

    def test_positive_is_mapping_only(self):
        decision = self.validate()
        self.assertEqual(4, decision.accepted_mappings)
        self.assertEqual(0, decision.publisher_authenticated_first_acquisitions)
        self.assertEqual(0, decision.publisher_authenticated_second_acquisitions)
        self.assertEqual(0, decision.source_bodies_authenticated)
        self.assertEqual(0, decision.raw_bodies_published)
        self.assertEqual("IN_PROGRESS", decision.phase1)

    def test_mapping_order_is_not_authority(self):
        value = json.loads(MAPPING)
        value["mapping_records"].reverse()
        self.assertEqual(4, self.validate(encoded(value)).accepted_mappings)

    def test_missing_and_duplicate_mapping_records_rejected(self):
        value = json.loads(MAPPING)
        value["mapping_records"].pop()
        self.rejected(encoded(value))
        value = json.loads(MAPPING)
        value["mapping_records"].append(copy.deepcopy(value["mapping_records"][0]))
        self.rejected(encoded(value))

    def test_non_bijective_and_unknown_ids_rejected(self):
        for field, replacement in [
            ("body_id", "SB-001"),
            ("source_id", "SRC-WAT-001"),
            ("shared_key", "WATER-SOURCE-BINDING-001"),
            ("body_id", "SB-999"),
            ("source_id", "SRC-WAT-999"),
        ]:
            value = json.loads(MAPPING)
            value["mapping_records"][1][field] = replacement
            self.rejected(encoded(value))

    def test_swapped_urls_and_sources_rejected(self):
        for a, b, field in [(0, 1, "canonical_url"), (0, 1, "source_id")]:
            value = json.loads(MAPPING)
            value["mapping_records"][a][field], value["mapping_records"][b][field] = (
                value["mapping_records"][b][field], value["mapping_records"][a][field]
            )
            self.rejected(encoded(value))

    def test_closed_schema_rejects_caller_flags_and_labels(self):
        for field, payload in [
            ("authenticated", True),
            ("http_status", 200),
            ("display_label", "water"),
            ("local_positive_control", True),
        ]:
            value = json.loads(MAPPING)
            value["mapping_records"][0][field] = payload
            self.rejected(encoded(value))

    def test_authority_identity_drift_rejected(self):
        changes = [
            ("commit", "main"),
            ("path", "../water_reference.json"),
            ("git_blob", "0" * 40),
            ("bytes", 1),
            ("sha256", "0" * 64),
            ("mode", "120000"),
            ("object_type", "tree"),
        ]
        for field, replacement in changes:
            value = json.loads(MAPPING)
            value["authority_records"][0][field] = replacement
            self.rejected(encoded(value))

    def test_upstream_source_bytes_and_url_drift_rejected(self):
        water = json.loads(WATER)
        water["sources"][0]["url"] = water["sources"][1]["url"]
        self.rejected(water=encoded(water))
        self.rejected(water=WATER + b" ")

    def test_exported_compatibility_tables_cannot_reauthorize_changed_repository_records(self):
        """Regression for the exact public-table rebinding/mutation bypass.

        The attack makes internally consistent water, rights and mapping bytes,
        including new caller-declared Git identity fields, while retaining the
        document's old reviewed authority heads.  Exported inspection snapshots
        must not become acceptance authority through mutation or rebinding.
        """
        import src.council.source_mapping as target

        changed_url = "https://example.invalid/benign-research-copy"
        water = json.loads(WATER)
        rights = json.loads(RIGHTS)
        mapping = json.loads(MAPPING)
        water["sources"][0]["url"] = changed_url
        for record in rights["sources"]:
            if record["source_id"] == "SRC-WAT-001":
                record["canonical_url"] = changed_url
        for record in mapping["mapping_records"]:
            if record["body_id"] == "SB-001":
                record["canonical_url"] = changed_url
        water_raw = encoded(water)
        rights_raw = encoded(rights)

        attacker_identities = copy.deepcopy(target.EXPECTED_IDENTITIES)
        for record_id, raw, commit, path in (
            ("REPO-WATER-REFERENCE", water_raw, "1" * 40, "caller/water.json"),
            ("REPO-CYCLE110-RIGHTS", rights_raw, "2" * 40, "caller/rights.json"),
        ):
            attacker_identities[record_id] = {
                "record_id": record_id,
                "commit": commit,
                "path": path,
                "mode": "100644",
                "object_type": "blob",
                "git_blob": target.git_blob_sha1(raw),
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
            }
        authority_by_id = {
            record["record_id"]: record for record in mapping["authority_records"]
        }
        for record_id in ("REPO-WATER-REFERENCE", "REPO-CYCLE110-RIGHTS"):
            authority_by_id[record_id].update(attacker_identities[record_id])
        mapping_raw = encoded(mapping)
        attacker_pairs = copy.deepcopy(target.EXPECTED_PAIRS)
        attacker_pairs["SB-001"] = ("SRC-WAT-001", changed_url)

        original_identities = target.EXPECTED_IDENTITIES
        original_pairs = target.EXPECTED_PAIRS
        try:
            attacks = ("mutate", "rebind")
            for attack in attacks:
                with self.subTest(attack=attack):
                    target.EXPECTED_IDENTITIES = copy.deepcopy(original_identities)
                    target.EXPECTED_PAIRS = copy.deepcopy(original_pairs)
                    if attack == "mutate":
                        target.EXPECTED_IDENTITIES.clear()
                        target.EXPECTED_IDENTITIES.update(copy.deepcopy(attacker_identities))
                        target.EXPECTED_PAIRS.clear()
                        target.EXPECTED_PAIRS.update(copy.deepcopy(attacker_pairs))
                    else:
                        target.EXPECTED_IDENTITIES = copy.deepcopy(attacker_identities)
                        target.EXPECTED_PAIRS = copy.deepcopy(attacker_pairs)
                    with self.assertRaisesRegex(
                        MappingAuthorityError, "^AUTHORITY_IDENTITY_DRIFT"
                    ):
                        target.validate_mapping(
                            mapping_raw,
                            water_reference_raw=water_raw,
                            envelope_raw=ENVELOPE,
                            rights_raw=rights_raw,
                        )
        finally:
            target.EXPECTED_IDENTITIES = original_identities
            target.EXPECTED_PAIRS = original_pairs

        # The unchanged repository-sealed fixture stays mapping-only after both
        # attacks; this does not promote any source-body authentication gate.
        self.assertEqual(4, self.validate().accepted_mappings)

    def test_body_slot_must_remain_unavailable_unverified(self):
        for field, replacement in [
            ("body_evidence_present", True),
            ("status", "AUTHENTICATED"),
        ]:
            envelope = json.loads(ENVELOPE)
            envelope["source_bodies"][0][field] = replacement
            self.rejected(envelope=encoded(envelope))

    def test_rights_must_preserve_absent_body_and_authentication(self):
        changes = [
            ("body_id", "SB-001"),
            ("immutable_binding_complete", True),
            ("first_acquisition", "PUBLISHER_AUTHENTICATED"),
            ("independent_second_acquisition", "PRESENT"),
        ]
        for field, replacement in changes:
            rights = json.loads(RIGHTS)
            rights["sources"][0][field] = replacement
            self.rejected(rights=encoded(rights))

    def test_missing_upstream_shared_key_records_rejected(self):
        rights = json.loads(RIGHTS)
        rights["sources"] = [
            item for item in rights["sources"] if item["source_id"] != "SRC-WAT-001"
        ]
        self.rejected(rights=encoded(rights))

        envelope = json.loads(ENVELOPE)
        envelope["source_bodies"] = [
            item for item in envelope["source_bodies"] if item["source_id"] != "SB-001"
        ]
        self.rejected(envelope=encoded(envelope))

    def test_gate_promotion_and_cycle95_relabel_rejected(self):
        for field, replacement in [
            ("source_bodies_authenticated", "4/4"),
            ("raw_bodies_published", 4),
            ("gate_promotions", 1),
            ("phase1", "COMPLETE"),
        ]:
            value = json.loads(MAPPING)
            value["gate_state"][field] = replacement
            self.rejected(encoded(value))
        value = json.loads(MAPPING)
        value["retained_failure"]["status"] = "ACCEPTED"
        self.rejected(encoded(value))

    def test_duplicate_json_keys_nonfinite_and_non_bytes_rejected(self):
        duplicate = MAPPING[:-2] + b',"schema_version":"other"}\n'
        self.rejected(duplicate)
        nonfinite = MAPPING.replace(b'"gate_promotions":0', b'"gate_promotions":NaN')
        self.rejected(nonfinite)
        with self.assertRaises(MappingAuthorityError):
            validate_mapping("not-bytes", water_reference_raw=WATER, envelope_raw=ENVELOPE, rights_raw=RIGHTS)  # type: ignore[arg-type]

    def test_every_raw_argument_requires_exact_bytes_before_hashing(self):
        import src.council.source_mapping as target

        raw_arguments = {
            "mapping_raw": MAPPING,
            "water_reference_raw": WATER,
            "envelope_raw": ENVELOPE,
            "rights_raw": RIGHTS,
        }
        original = target.hashlib.sha256
        observed = []

        def spy(value=b""):
            observed.append(type(value).__name__)
            return original(value)

        target.hashlib.sha256 = spy
        try:
            for parameter, raw in raw_arguments.items():
                for wrong in (bytearray(raw), memoryview(raw), raw.decode("utf-8"), None, False, len(raw)):
                    with self.subTest(parameter=parameter, wrong_type=type(wrong).__name__):
                        observed.clear()
                        kwargs = dict(raw_arguments)
                        kwargs[parameter] = wrong
                        with self.assertRaisesRegex(MappingAuthorityError, "^RAW_BYTES_REQUIRED"):
                            target.validate_mapping(
                                kwargs.pop("mapping_raw"),
                                water_reference_raw=kwargs["water_reference_raw"],
                                envelope_raw=kwargs["envelope_raw"],
                                rights_raw=kwargs["rights_raw"],
                            )
                        self.assertEqual([], observed)
        finally:
            target.hashlib.sha256 = original

    def test_git_blob_helper_rejects_every_non_exact_bytes_before_hashing(self):
        import src.council.source_mapping as target

        class BytesSubclass(bytes):
            pass

        original = target.hashlib.sha1
        observed = []

        def spy(value=b""):
            observed.append(type(value).__name__)
            return original(value)

        target.hashlib.sha1 = spy
        try:
            valid = b"public raw boundary"
            for wrong in (
                bytearray(valid), memoryview(valid), BytesSubclass(valid),
                valid.decode("utf-8"), None, False, len(valid), [], (), {},
            ):
                with self.subTest(wrong_type=type(wrong).__name__):
                    observed.clear()
                    with self.assertRaisesRegex(MappingAuthorityError, "^RAW_BYTES_REQUIRED"):
                        git_blob_sha1(wrong)  # type: ignore[arg-type]
                    self.assertEqual([], observed)
            observed.clear()
            self.assertEqual("408cab26da803e1b34711abf432594e60f8afc5f", git_blob_sha1(valid))
            self.assertEqual(["bytes"], observed)
        finally:
            target.hashlib.sha1 = original

    def test_internal_identity_helper_rejects_non_exact_bytes_before_hashing(self):
        import src.council.source_mapping as target

        expected = copy.deepcopy(target.EXPECTED_IDENTITIES["REPO-WATER-REFERENCE"])
        original = target.hashlib.sha256
        observed = []

        def spy(value=b""):
            observed.append(type(value).__name__)
            return original(value)

        target.hashlib.sha256 = spy
        try:
            for wrong in (bytearray(WATER), memoryview(WATER), WATER.decode("utf-8"), None, False):
                with self.subTest(wrong_type=type(wrong).__name__):
                    observed.clear()
                    with self.assertRaisesRegex(MappingAuthorityError, "^RAW_BYTES_REQUIRED"):
                        target._verify_identity(copy.deepcopy(expected), wrong, copy.deepcopy(expected))
                    self.assertEqual([], observed)
        finally:
            target.hashlib.sha256 = original

    def test_json_limit_type_range_and_predecode_depth_are_typed(self):
        import src.council.source_mapping as target

        class IntSubclass(int):
            pass

        for wrong in (None, True, 1.0, "100", IntSubclass(100), [], {}):
            with self.subTest(wrong_type=type(wrong).__name__):
                with self.assertRaises(MappingAuthorityError):
                    target.strict_json(b"{}", max_bytes=wrong)
        for wrong in (0, -1, target.MAX_JSON_BYTES + 1):
            with self.subTest(wrong=wrong):
                with self.assertRaisesRegex(MappingAuthorityError, "^JSON_SIZE_LIMIT_OUT_OF_RANGE"):
                    target.strict_json(b"{}", max_bytes=wrong)
        too_deep = (b'{"a":' * (target.MAX_JSON_DEPTH + 1)) + b"0" + (b"}" * (target.MAX_JSON_DEPTH + 1))
        with self.assertRaisesRegex(MappingAuthorityError, "^JSON_DEPTH_OUT_OF_RANGE"):
            target.strict_json(too_deep)
        self.assertEqual({"text": "[{}]"}, target.strict_json(b'{"text":"[{}]"}'))

    def test_internal_depth_helper_has_independent_exact_type_boundary(self):
        import src.council.source_mapping as target

        class BytesSubclass(bytes):
            pass

        class IntSubclass(int):
            pass

        class StrSubclass(str):
            pass

        valid = b'{"x":[]}'
        wrong_raw = (
            bytearray(valid), memoryview(valid), BytesSubclass(valid),
            valid.decode("utf-8"), StrSubclass(valid.decode("utf-8")),
            list(valid), tuple(valid), None, False, len(valid),
        )
        for wrong in wrong_raw:
            with self.subTest(raw_type=type(wrong).__name__):
                with self.assertRaisesRegex(MappingAuthorityError, "^RAW_BYTES_REQUIRED"):
                    target._enforce_json_depth(wrong)

        wrong_limits = (None, False, True, 0.0, "64", StrSubclass("64"), IntSubclass(64), [], {}, b"64")
        for wrong in wrong_limits:
            with self.subTest(limit_type=type(wrong).__name__):
                with self.assertRaisesRegex(MappingAuthorityError, "^TYPED_INTEGER_REQUIRED"):
                    target._enforce_json_depth(valid, max_depth=wrong)
        for wrong in (0, -1, target.MAX_JSON_DEPTH + 1):
            with self.subTest(limit=wrong):
                with self.assertRaisesRegex(MappingAuthorityError, "^JSON_DEPTH_LIMIT_OUT_OF_RANGE"):
                    target._enforce_json_depth(valid, max_depth=wrong)
        target._enforce_json_depth(valid, max_depth=target.MAX_JSON_DEPTH)

    def test_unicode_surrogates_are_recursively_rejected_but_scalars_remain_valid(self):
        import src.council.source_mapping as target

        rejected = (
            b'{"x":"\\ud800"}',
            b'{"x":"\\udfff"}',
            b'{"x":"\\udfff\\ud800"}',
            b'{"outer":[{"inner":"\\ud800"}]}',
            b'{"\\ud800":"value"}',
        )
        for raw in rejected:
            with self.subTest(raw=raw):
                with self.assertRaisesRegex(MappingAuthorityError, "^UNICODE_SURROGATE_REJECTED"):
                    target.strict_json(raw)

        self.assertEqual({"x": "\U0001f600"}, target.strict_json(b'{"x":"\\ud83d\\ude00"}'))
        self.assertEqual({"x": "\U0001f600"}, target.strict_json('{"x":"\U0001f600"}'.encode("utf-8")))

    def test_unicode_helper_has_exact_recursive_type_boundary(self):
        import src.council.source_mapping as target

        class StrSubclass(str):
            pass

        class DictSubclass(dict):
            pass

        class ListSubclass(list):
            pass

        class IntSubclass(int):
            pass

        for value in (
            StrSubclass("x"), DictSubclass(x="ok"), ListSubclass(["ok"]),
            IntSubclass(1), 1.0, b"x", ("x",),
        ):
            with self.subTest(value_type=type(value).__name__):
                with self.assertRaisesRegex(MappingAuthorityError, "^JSON_VALUE_TYPE_REQUIRED"):
                    target._reject_unicode_surrogates(value)

        with self.assertRaisesRegex(MappingAuthorityError, "^TYPED_STRING_REQUIRED"):
            target._reject_unicode_surrogates({StrSubclass("x"): "ok"})
        with self.assertRaisesRegex(MappingAuthorityError, "^UNICODE_SURROGATE_REJECTED"):
            target._reject_unicode_surrogates({"outer": ["ok", {"bad": "\ud800"}]})
        target._reject_unicode_surrogates({"emoji": "\U0001f600", "values": [None, True, 1]})

    def test_document_identity_and_non_authority_notice_are_exact(self):
        for field, replacement, code in [
            ("candidate_id", "ATTACKER-CANDIDATE", "CANDIDATE_ID_DRIFT"),
            ("candidate_id", None, "TYPED_STRING_REQUIRED"),
            ("non_authority_notice", "ALL BODIES AUTHENTICATED", "NON_AUTHORITY_NOTICE_DRIFT"),
            ("non_authority_notice", None, "TYPED_STRING_REQUIRED"),
        ]:
            value = json.loads(MAPPING)
            value[field] = replacement
            with self.assertRaisesRegex(MappingAuthorityError, f"^{code}"):
                self.validate(encoded(value))

    def test_all_mapping_identifiers_fail_closed_on_wrong_types(self):
        attacks = [
            ("body_id", 1), ("source_id", 1), ("shared_key", 1),
            ("body_id", None), ("source_id", None), ("shared_key", None),
            ("body_id", ["SB-001"]), ("source_id", {"id": "SRC-WAT-001"}),
            ("shared_key", True),
        ]
        for field, replacement in attacks:
            value = json.loads(MAPPING)
            value["mapping_records"][0][field] = replacement
            with self.assertRaisesRegex(MappingAuthorityError, "^TYPED_STRING_REQUIRED"):
                self.validate(encoded(value))

    def test_huge_integer_is_typed_before_conversion(self):
        attack = MAPPING.replace(
            b'"gate_promotions":0',
            b'"gate_promotions":' + b"9" * 5000,
        )
        with self.assertRaisesRegex(MappingAuthorityError, "^JSON_INTEGER_OUT_OF_RANGE"):
            self.validate(attack)

    def test_numeric_gate_and_retained_failure_fields_require_exact_json_integers(self):
        structured_attacks = [
            ("gate_state", "raw_bodies_published", False),
            ("gate_state", "raw_bodies_published", True),
            ("gate_state", "gate_promotions", False),
            ("gate_state", "gate_promotions", True),
            ("retained_failure", "cycle", False),
            ("retained_failure", "cycle", True),
            ("gate_state", "raw_bodies_published", "0"),
            ("gate_state", "gate_promotions", "-0"),
            ("retained_failure", "cycle", "95"),
            ("retained_failure", "cycle", "9.5e1"),
        ]
        for parent, field, replacement in structured_attacks:
            with self.subTest(parent=parent, field=field, replacement=replacement):
                value = json.loads(MAPPING)
                value[parent][field] = replacement
                with self.assertRaisesRegex(MappingAuthorityError, "^TYPED_INTEGER_REQUIRED"):
                    self.validate(encoded(value))

        float_tokens = [b"0.0", b"-0.0", b"95.0", b"0e0", b"9.5e1"]
        for token in float_tokens:
            with self.subTest(token=token):
                attack = MAPPING.replace(b'"cycle":95', b'"cycle":' + token)
                with self.assertRaisesRegex(MappingAuthorityError, "^JSON_FLOAT_REJECTED"):
                    self.validate(attack)


if __name__ == "__main__":
    unittest.main()
