from __future__ import annotations

from copy import deepcopy
from dataclasses import FrozenInstanceError
from datetime import datetime, timezone
import json
import unittest

from src.brahma.publisher_manifest_contract import (
    CONTRACT_AUTHORITY,
    CONTRACT_STATUS,
    DIGEST_TARGET,
    POLICY_VERSION,
    REQUIRED_EXCLUSIONS,
    SCHEMA_VERSION,
    SIGNATURE_ALGORITHM,
    SIGNATURE_PROFILE,
    PublisherManifestValidation,
    ValidationContext,
    validate_publisher_manifest_contract,
    validate_publisher_manifest_json,
)


def valid_manifest() -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "policy_version": POLICY_VERSION,
        "manifest_id": "TEST-ONLY-MANIFEST-V1",
        "issuer": {
            "agency": "TEST ONLY Synthetic Publisher",
            "authorized_role": "TEST ONLY Fixture Signer",
            "key_id": "test-only-cms-key-01",
        },
        "object_identity": {
            "package_id": "TEST-PACKAGE-001",
            "granule_id": "TEST-GRANULE-001",
            "premis_object_id": "TEST-PREMIS-OBJECT-001",
            "premis_event_id": "TEST-PREMIS-EVENT-001",
        },
        "bibliographic": {
            "collection": "TEST ONLY Synthetic Collection",
            "title": "TEST ONLY Synthetic XML Artifact",
            "volume": "TEST-VOLUME-1",
            "edition": "TEST-EDITION-1",
            "revision": "TEST-REVISION-1",
        },
        "resource": {
            "canonical_uri": "https://example.invalid/test-artifacts/test-only.xml",
            "filename": "test-only.xml",
            "mime_type": "application/xml",
            "charset": "UTF-8",
            "content_encoding": "IDENTITY_AFTER_HTTP_CONTENT_CODING_REMOVAL",
        },
        "digest": {
            "target": DIGEST_TARGET,
            "algorithm": "SHA-256",
            "value": "a" * 64,
            "byte_count": 1_024,
        },
        "lifecycle": {
            "published_at": "2025-01-01T00:00:00Z",
            "reprocessed_at": "2025-01-02T00:00:00Z",
        },
        "versioning": {
            "manifest_version": 1,
            "supersedes_manifest_id": None,
            "supersedes_manifest_version": None,
        },
        "signature": {
            "profile": SIGNATURE_PROFILE,
            "algorithm": SIGNATURE_ALGORITHM,
            "cms": {
                "detached": True,
                "signed_attrs_present": True,
                "content_type_oid": "1.2.840.113549.1.7.1",
                "message_digest_attribute": "REQUIRED",
                "content_type_attribute": "REQUIRED",
            },
            "timestamp": {
                "profile": "RFC3161",
                "required": True,
                "timestamp_utc": "2025-01-02T00:00:01Z",
            },
            "validation_material": {
                "certificate_chain_embedded": True,
                "ocsp_embedded": True,
                "crl_embedded": True,
                "custody_receipt_id": "TEST-CUSTODY-0001",
                "signer_certificate_sha256": "b" * 64,
            },
        },
        "scope": {
            "purpose": "PUBLISHER_AUTHENTICATION_ONLY",
            "exclusions": list(REQUIRED_EXCLUSIONS),
        },
        "contract_boundary": {
            "status": CONTRACT_STATUS,
            "authority": CONTRACT_AUTHORITY,
        },
    }


def context() -> ValidationContext:
    return ValidationContext(observed_at="2026-09-18T03:00:00Z")


def set_path(value: dict, path: tuple[str, ...], replacement) -> dict:
    result = deepcopy(value)
    node = result
    for part in path[:-1]:
        node = node[part]
    node[path[-1]] = replacement
    return result


class PublisherManifestContractTests(unittest.TestCase):
    def assert_rejected(self, value: dict, pattern: str | None = None) -> None:
        with self.assertRaisesRegex(ValueError, pattern or ".+"):
            validate_publisher_manifest_contract(value, context=context())

    def test_valid_contract_is_immutable_and_permanently_nonauthenticating(self):
        result = validate_publisher_manifest_contract(valid_manifest(), context=context())
        self.assertEqual(result.status, "CONTRACT_VALID_ONLY")
        self.assertEqual(result.authority, "NON_AUTHENTICATING")
        self.assertFalse(result.authenticated)
        self.assertFalse(result.accepted)
        self.assertEqual(result.manifest.digest.byte_count, 1_024)
        self.assertIsInstance(result.manifest.scope.exclusions, tuple)
        with self.assertRaises(FrozenInstanceError):
            result.manifest.digest.value = "0" * 64
        with self.assertRaises(FrozenInstanceError):
            result.status = "ACCEPT"

    def test_direct_construction_cannot_claim_authority(self):
        valid = validate_publisher_manifest_contract(valid_manifest(), context=context())
        with self.assertRaises(TypeError):
            PublisherManifestValidation(valid.manifest)
        with self.assertRaises(TypeError):
            PublisherManifestValidation(
                manifest=valid.manifest, status="ACCEPT", authority="AUTHENTICATED"
            )

    def test_unknown_and_missing_keys_fail_at_every_schema_level(self):
        nested = [
            (), ("issuer",), ("object_identity",), ("bibliographic",), ("resource",),
            ("digest",), ("lifecycle",), ("versioning",), ("signature",),
            ("signature", "cms"), ("signature", "timestamp"),
            ("signature", "validation_material"), ("scope",), ("contract_boundary",),
        ]
        for path in nested:
            with self.subTest(path=path, attack="unknown"):
                attacked = deepcopy(valid_manifest())
                node = attacked
                for part in path:
                    node = node[part]
                node["injected_authority"] = "ACCEPT"
                self.assert_rejected(attacked, "unknown or missing")
            with self.subTest(path=path, attack="missing"):
                attacked = deepcopy(valid_manifest())
                node = attacked
                for part in path:
                    node = node[part]
                node.pop(next(iter(node)))
                self.assert_rejected(attacked, "unknown or missing")

    def test_bool_is_not_accepted_as_integer(self):
        self.assert_rejected(set_path(valid_manifest(), ("digest", "byte_count"), True))
        self.assert_rejected(set_path(valid_manifest(), ("versioning", "manifest_version"), True))

    def test_unicode_control_and_normalization_ambiguity_fail(self):
        attacks = [
            (("manifest_id",), "GPO-\u202eXML"),
            (("issuer", "agency"), "GPO\nOffice"),
            (("issuer", "authorized_role"), "Auth\u200dorized"),
            (("bibliographic", "title"), "Proteccio\u0301n"),
            (("bibliographic", "collection"), "CFR\ufeff"),
            (("object_identity", "package_id"), "CFR-\u0430"),
        ]
        for path, payload in attacks:
            with self.subTest(path=path, payload=repr(payload)):
                self.assert_rejected(set_path(valid_manifest(), path, payload))

    def test_free_form_text_is_bounded_by_code_points_and_utf8_bytes(self):
        self.assert_rejected(
            set_path(valid_manifest(), ("bibliographic", "title"), "A" * 1_025),
            "1024-byte text bound",
        )
        self.assert_rejected(
            set_path(valid_manifest(), ("bibliographic", "title"), "é" * 513),
            "1024-byte text bound",
        )

    def test_url_authority_query_fragment_and_path_attacks_fail(self):
        base = "test-only.xml"
        attacks = [
            "http://www.govinfo.gov/content/" + base,
            "https://user@www.govinfo.gov/content/" + base,
            "https://www.govinfo.gov:443/content/" + base,
            "https://WWW.govinfo.gov/content/" + base,
            "https://www.govinfo.gov/content/" + base + "?download=1",
            "https://www.govinfo.gov/content/" + base + "#signed",
            "https://www.govinfo.gov/content/../" + base,
            "https://www.govinfo.gov/content/%2e%2e/" + base,
            "https://www.govinfo.gov//content/" + base,
            "https://www.govinfo.gov/content\\" + base,
        ]
        for attack in attacks:
            with self.subTest(attack=attack):
                self.assert_rejected(set_path(valid_manifest(), ("resource", "canonical_uri"), attack))

    def test_filename_path_traversal_and_uri_mismatch_fail(self):
        for attack in ["../x.xml", "x/evil.xml", "x\\evil.xml", "..xml", "x.XML", ".hidden.xml"]:
            with self.subTest(attack=attack):
                self.assert_rejected(set_path(valid_manifest(), ("resource", "filename"), attack))
        self.assert_rejected(set_path(valid_manifest(), ("resource", "filename"), "other.xml"), "basename")

    def test_exact_resource_representation_is_mandatory(self):
        attacks = [
            (("resource", "mime_type"), "text/xml"),
            (("resource", "charset"), "utf-8"),
            (("resource", "content_encoding"), "gzip"),
            (("digest", "target"), "CANONICALIZED_XML"),
            (("digest", "target"), "ZIP_ARCHIVE_OCTETS"),
            (("digest", "target"), "SIGNED_PDF_OCTETS"),
        ]
        for path, value in attacks:
            with self.subTest(path=path, value=value):
                self.assert_rejected(set_path(valid_manifest(), path, value))

    def test_digest_algorithm_case_length_and_byte_bounds_fail(self):
        attacks = [
            (("digest", "algorithm"), "sha256"),
            (("digest", "algorithm"), "SHA-512"),
            (("digest", "value"), "A" * 64),
            (("digest", "value"), "0" * 63),
            (("digest", "value"), "0" * 65),
            (("digest", "byte_count"), 0),
            (("digest", "byte_count"), -1),
            (("digest", "byte_count"), 2**63),
            (("digest", "byte_count"), 5_377_715.0),
        ]
        for path, value in attacks:
            with self.subTest(path=path, value=value):
                self.assert_rejected(set_path(valid_manifest(), path, value))

    def test_timestamp_offsets_naive_invalid_future_and_order_fail(self):
        attacks = [
            (("lifecycle", "published_at"), "2024-07-01T00:00:00+00:00"),
            (("lifecycle", "published_at"), "2024-07-01T00:00:00"),
            (("lifecycle", "published_at"), "2024-02-30T00:00:00Z"),
            (("lifecycle", "published_at"), "2026-03-01T00:00:00Z"),
            (("lifecycle", "reprocessed_at"), "2027-01-01T00:00:00Z"),
            (("signature", "timestamp", "timestamp_utc"), "2024-12-01T00:00:00Z"),
            (("signature", "timestamp", "timestamp_utc"), "2027-01-01T00:00:00Z"),
        ]
        for path, value in attacks:
            with self.subTest(path=path, value=value):
                self.assert_rejected(set_path(valid_manifest(), path, value))

    def test_initial_manifest_replay_or_supersedes_ambiguity_fails(self):
        attacked = set_path(valid_manifest(), ("versioning", "supersedes_manifest_id"), "OLDER")
        attacked["versioning"]["supersedes_manifest_version"] = 0
        self.assert_rejected(attacked)
        replay_context = ValidationContext(
            observed_at="2026-09-18T03:00:00Z",
            latest_manifest_id="OLDER", latest_manifest_version=1,
            latest_reprocessed_at="2025-01-01T12:00:00Z",
        )
        with self.assertRaisesRegex(ValueError, "replay"):
            validate_publisher_manifest_contract(valid_manifest(), context=replay_context)

    def test_successor_requires_exact_latest_state_and_strictly_new_time(self):
        successor = valid_manifest()
        successor["manifest_id"] = "TEST-ONLY-MANIFEST-V2"
        successor["versioning"] = {
            "manifest_version": 2,
            "supersedes_manifest_id": "TEST-ONLY-MANIFEST-V1",
            "supersedes_manifest_version": 1,
        }
        previous = ValidationContext(
            observed_at="2026-09-18T03:00:00Z",
            latest_manifest_id="TEST-ONLY-MANIFEST-V1",
            latest_manifest_version=1,
            latest_reprocessed_at="2025-01-01T12:00:00Z",
        )
        self.assertEqual(
            validate_publisher_manifest_contract(successor, context=previous).status,
            CONTRACT_STATUS,
        )
        with self.assertRaisesRegex(ValueError, "replay context"):
            validate_publisher_manifest_contract(successor, context=context())
        wrong = ValidationContext(
            observed_at="2026-09-18T03:00:00Z", latest_manifest_id="DIFFERENT",
            latest_manifest_version=1, latest_reprocessed_at="2025-01-01T12:00:00Z",
        )
        with self.assertRaisesRegex(ValueError, "latest observed"):
            validate_publisher_manifest_contract(successor, context=wrong)
        stale = deepcopy(successor)
        stale["lifecycle"]["reprocessed_at"] = "2025-01-01T12:00:00Z"
        stale["signature"]["timestamp"]["timestamp_utc"] = "2025-01-01T12:00:01Z"
        with self.assertRaisesRegex(ValueError, "stale or replayed"):
            validate_publisher_manifest_contract(stale, context=previous)

    def test_version_gaps_and_partial_context_fail(self):
        attacked = valid_manifest()
        attacked["versioning"] = {
            "manifest_version": 3,
            "supersedes_manifest_id": "V1",
            "supersedes_manifest_version": 1,
        }
        self.assert_rejected(attacked, "contiguous")
        with self.assertRaisesRegex(ValueError, "together"):
            validate_publisher_manifest_contract(
                valid_manifest(), context=ValidationContext(
                    observed_at="2026-09-18T03:00:00Z", latest_manifest_id="V1"
                )
            )

    def test_unsupported_profiles_algorithms_and_jws_injections_fail(self):
        attacks = [
            (("signature", "profile"), "JWS"),
            (("signature", "algorithm"), "none"),
            (("signature", "algorithm"), "HS256"),
            (("signature", "algorithm"), "RS256"),
        ]
        for path, value in attacks:
            with self.subTest(path=path, value=value):
                self.assert_rejected(set_path(valid_manifest(), path, value))
        for injected in ["alg", "jku", "x5u", "kid_url", "signature_url"]:
            attacked = valid_manifest()
            attacked["signature"][injected] = "https://attacker.invalid/key"
            with self.subTest(injected=injected):
                self.assert_rejected(attacked, "unknown or missing")

    def test_xmldsig_transforms_external_and_partial_references_fail(self):
        for injected, value in [
            ("transforms", ["canonicalize"]),
            ("reference_uri", "https://attacker.invalid/body.xml"),
            ("xpath", "//section[1]"),
            ("partial_reference", True),
        ]:
            attacked = valid_manifest()
            attacked["signature"]["cms"][injected] = value
            with self.subTest(injected=injected):
                self.assert_rejected(attacked, "unknown or missing")

    def test_cms_signed_attributes_are_mandatory(self):
        attacks = [
            (("signature", "cms", "detached"), False),
            (("signature", "cms", "signed_attrs_present"), False),
            (("signature", "cms", "content_type_oid"), "1.2.840.113549.1.7.2"),
            (("signature", "cms", "message_digest_attribute"), "OMITTED"),
            (("signature", "cms", "content_type_attribute"), "OMITTED"),
        ]
        for path, value in attacks:
            with self.subTest(path=path):
                self.assert_rejected(set_path(valid_manifest(), path, value))

    def test_rfc3161_revocation_chain_and_custody_are_mandatory(self):
        attacks = [
            (("signature", "timestamp", "profile"), "LOCAL_CLOCK"),
            (("signature", "timestamp", "required"), False),
            (("signature", "validation_material", "certificate_chain_embedded"), False),
            (("signature", "validation_material", "ocsp_embedded"), False),
            (("signature", "validation_material", "crl_embedded"), False),
            (("signature", "validation_material", "custody_receipt_id"), ""),
            (("signature", "validation_material", "signer_certificate_sha256"), "2" * 63),
        ]
        for path, value in attacks:
            with self.subTest(path=path):
                self.assert_rejected(set_path(valid_manifest(), path, value))

    def test_scope_widening_or_omitted_exclusions_fail(self):
        for purpose in ["SCIENTIFIC_ACCEPTANCE", "LEGAL_STATUS", "PHASE1_ACCEPTANCE", "ALL_GATES"]:
            with self.subTest(purpose=purpose):
                self.assert_rejected(set_path(valid_manifest(), ("scope", "purpose"), purpose))
        omitted = valid_manifest()
        omitted["scope"]["exclusions"].pop()
        self.assert_rejected(omitted)
        reordered = valid_manifest()
        reordered["scope"]["exclusions"].reverse()
        self.assert_rejected(reordered)
        widened = valid_manifest()
        widened["scope"]["exclusions"].append("EXCEPT_WHEN_CALLER_APPROVES")
        self.assert_rejected(widened)

    def test_contract_boundary_cannot_claim_acceptance_or_authentication(self):
        for path, value in [
            (("contract_boundary", "status"), "ACCEPT"),
            (("contract_boundary", "status"), "AUTHENTICATED"),
            (("contract_boundary", "authority"), "PUBLISHER_AUTHENTICATED"),
            (("contract_boundary", "authority"), "AUTHORITATIVE"),
        ]:
            with self.subTest(path=path, value=value):
                self.assert_rejected(set_path(valid_manifest(), path, value))

    def test_strict_json_rejects_duplicate_keys_bom_nonfinite_and_nonbytes(self):
        payload = json.dumps(valid_manifest(), separators=(",", ":")).encode()
        self.assertEqual(validate_publisher_manifest_json(payload, context=context()).status, CONTRACT_STATUS)
        duplicate = payload[:-1] + b',"schema_version":"evil"}'
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            validate_publisher_manifest_json(duplicate, context=context())
        with self.assertRaisesRegex(ValueError, "BOM"):
            validate_publisher_manifest_json(b"\xef\xbb\xbf" + payload, context=context())
        nonfinite = payload.replace(b'"byte_count":1024', b'"byte_count":NaN')
        with self.assertRaisesRegex(ValueError, "non-finite"):
            validate_publisher_manifest_json(nonfinite, context=context())
        with self.assertRaises(TypeError):
            validate_publisher_manifest_json(payload.decode(), context=context())

    def test_strict_json_rejects_payload_over_65536_bytes_before_decoding(self):
        with self.assertRaisesRegex(ValueError, "exceeds 65536 bytes"):
            validate_publisher_manifest_json(b"{" + b" " * 65_536, context=context())


if __name__ == "__main__":
    unittest.main()
