"""Cycle 53 repository-backed safe-water contract and semantic regressions."""

from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from src.brahma.evidence_adapter import (
    EvidencePackageReceipt, load_evidence_package, validate_evidence_package,
    verify_evidence_receipt,
)
from src.brahma.resources import (
    QuantityKind, QuantityLabel, QuantityStatus, ResourceLedger, ResourceQuantity,
)
from src.brahma.safe_water import (
    Applicability, SafeWaterBrahmaEngine, SafeWaterNode, SafeWaterPathway,
    SafeWaterRequest, ScaleLevel, _blueprint_fingerprint,
)
from src.brahma.schemas import (
    BrahmaResearchBlueprint, BrahmaResearchRequest, CandidatePathway,
    DecompositionNode, EvidenceState,
)

ROOT = Path(__file__).resolve().parents[1]
AUTHORITY_REL = (
    "research/operations/authorities/"
    "20260912T155925Z-pr12-b01-b05-remediation.json"
)
TRUSTED_PATHS = (
    "research/evidence/packages/safe-water-cycle53.v1.json",
    "src/brahma/__init__.py",
    "src/brahma/evidence_adapter.py",
    "src/brahma/evidence_package_manifest.v2.json",
    "src/brahma/legacy_guards.py",
    "src/brahma/resources.py",
    "src/brahma/safe_water.py",
    "src/brahma/schemas.py",
)
AUTHORITY_COMMIT = "05baca08e86af558944d9c1d2a26053b14ac52e6"
AUTHORITY_TREE = "3ef45ba7ee75b275417940778b95cf5e3d09ef7f"
AUTHORITY_BLOB = "d26aaf9cd970dd08ea6437173657e6e03a217458"


class BrahmaSafeWaterContractTests(unittest.TestCase):
    @staticmethod
    def _git_object(root, *args, input_text=None):
        return subprocess.run(
            ("/usr/bin/git", "-C", str(root), *args), input=input_text,
            check=True, capture_output=True, text=True,
        ).stdout.strip()

    @classmethod
    def _materialize_exact_authority(cls):
        """Rebuild the authenticated Git objects without trusting a local fixture commit."""

        root = cls.authority_root
        subprocess.run(("/usr/bin/git", "init", "-q", str(root)), check=True)
        authority = (
            '{"authority_branch":"om-research-operations","disposition":"CANDIDATE_ONLY",'
            '"issued_from_checkpoint":"e5da033de28681c33ee2e4d696d4fa9ae1bb2fe1",'
            '"repository":"dev091/Project-Om","schema_version":'
            '"project-om.brahma-water-authority.v1","status":'
            '"AUTHORIZED_FOR_INDEPENDENT_REVIEW","target":{"parent":'
            '"64884c229a1bbe46a81e64120507140c36a79b4c","pull_request":15,'
            '"revision":"e840dd2bdaf1ecbea5373d3c0aace12e16cbb015","tree":'
            '"31ce7b89685eab6be600c653fa6e4eea3c64554e","trusted_path_blobs":{'
            '"research/evidence/packages/safe-water-cycle53.v1.json":'
            '"fde2a65241ebde3c5873dd8774771ec6735b8990","src/brahma/evidence_adapter.py":'
            '"fbc53e284a95f57daabe93f7e4bb430de3f5858b",'
            '"src/brahma/evidence_package_manifest.v2.json":'
            '"554721d11cc0dba3134e9ae0e33d4e64b0f9468a","src/brahma/resources.py":'
            '"9605aec4b760a0790a221d7977b724480574f3fc","src/brahma/safe_water.py":'
            '"067b94deecc40e7c0352e755f3d8a5847a3050a1"}},"task_id":'
            '"phase1-brahma-water-contract-4/ai_for_science::computational_scientist"}\n'
        )
        path = root / AUTHORITY_REL
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(authority)
        assert cls._git_object(root, "hash-object", "-w", str(path)) == AUTHORITY_BLOB

        def tree(expected, entries):
            body = "".join(f"{mode} {kind} {sha}\t{name}\n"
                           for mode, kind, sha, name in entries)
            actual = cls._git_object(root, "mktree", "--missing", input_text=body)
            assert actual == expected

        tree("4884c316afb8426f338f3154cdb3a8aaaa6290e4", [
            ("100644", "blob", "d0118a52cdf4026f36c6065928f7874b4b95337c", "20260912T135551Z-pr10-water-target.json"),
            ("100644", "blob", AUTHORITY_BLOB, "20260912T155925Z-pr12-b01-b05-remediation.json"),
            ("100644", "blob", "e33ea6bfe9cf83c6d8bcb127a4ee6b11ba02e7b9", "20260912T155925Z-pr14-water-target.json"),
        ])
        tree("7f4c8de5b8c4beb2d07a6e077acf4d01ca86d734", [
            ("100644", "blob", "f8ba29947361f087cc5e63eb625c1c6b97ceaa3a", "README.md"),
            ("100644", "blob", "0074ad2a973f12b24c99774ffae6357e2639d9d2", "activation.json"),
            ("040000", "tree", "4884c316afb8426f338f3154cdb3a8aaaa6290e4", "authorities"),
            ("100644", "blob", "3af181d29a6c343185b0eae76789862a15a4ae51", "automation-prompt.md"),
            ("040000", "tree", "f69e563ee7496dc2dc79cea6a109d07322a2cba4", "cycles"),
            ("100644", "blob", "2aafb5e9cefcb9e8f82d6679ef881c72719ff1e1", "execution-state.json"),
            ("040000", "tree", "e7bb07fdc9c05ac0f3f678527fb2a3c464de9679", "results"),
            ("040000", "tree", "dcbf3e557043f587465a875f39889dc2b4ac9eea", "runs"),
            ("100644", "blob", "a414cf1bc69d0db8077b6435346165d512dc6c43", "session-execution.json"),
            ("100644", "blob", "c5355c058b50aeb3696fd3ad6d59214516341025", "team-backlog.json"),
        ])
        tree("a8f3364f27f356eb774fd4d63d2822b8e1c8e47a", [
            ("100644", "blob", "933d9fad601f7c6aa9a84c0a92733e7bf37f51b8", "PRACTICAL-99-GATES.md"),
            ("100644", "blob", "576d9e56873540d2a83222b391f2c301aa203d7c", "QUALITY-BENCHMARKS.md"),
            ("100644", "blob", "1d8e8782e6a7fa6e4f71e163330ac22ccc052a84", "README.md"),
            ("100644", "blob", "3707ff46bf505970d6f1318bb6a15040d3d13cc9", "RESEARCH-99-PROTOCOL.md"),
            ("100644", "blob", "7e167ace4db01204fe509c30a4baa36e38fe3f67", "SIX-MONTH-EXECUTION-PLAN.md"),
            ("040000", "tree", "b9b3d35f5081bd4bb821e5dbe3d20839f4685fdd", "cycles"),
            ("040000", "tree", "7f4c8de5b8c4beb2d07a6e077acf4d01ca86d734", "operations"),
        ])
        tree(AUTHORITY_TREE, [
            ("040000", "tree", "77a2019b0210b26c2eb4aee233baca2e9785d079", ".github"),
            ("100644", "blob", "b91a2e97a810c1d27e7a762824b13ff573535266", "README.md"),
            ("040000", "tree", "b2b44ae9252b506381828f600253df5129944032", "agents"),
            ("040000", "tree", "f36042e34003b040799179c33b8fbb0cdb98d286", "benchmarks"),
            ("040000", "tree", "974729dbe6b56ebcec0f06d5b6df4d699ea1e786", "docs"),
            ("100644", "blob", "e86080144b53bafe68e225dcfdc500b960fca6d5", "render.yaml"),
            ("100644", "blob", "7656d7b21d8eec8fe452fede6681ae02b668815a", "requirements.txt"),
            ("040000", "tree", "a8f3364f27f356eb774fd4d63d2822b8e1c8e47a", "research"),
            ("040000", "tree", "255bf6f37da3aa47fded1e54b678899c55bf6ad7", "skills"),
            ("040000", "tree", "0c258c92b960d58637590ce468272eab26c3f23f", "src"),
            ("040000", "tree", "92200191f4cc677e361f5e516a102f5ebbc07498", "tests"),
            ("040000", "tree", "d3223adc9dff478939b7ba1d11b8d49020f8076c", "validation"),
        ])
        raw_commit = (
            f"tree {AUTHORITY_TREE}\n"
            "parent 033fff352f0f9f09d052cb5b9ff6866e9e2e391d\n"
            "author Rahul Dev Verseya <74716369+dev091@users.noreply.github.com> 1789229762 -0400\n"
            "committer Rahul Dev Verseya <74716369+dev091@users.noreply.github.com> 1789229762 -0400\n\n"
            "ops(cycle57): authorize exact PR15 safety target"
        )
        actual = cls._git_object(root, "hash-object", "-t", "commit", "-w", "--stdin",
                                 input_text=raw_commit)
        assert actual == AUTHORITY_COMMIT
        cls._git_object(root, "update-ref", "refs/heads/om-research-operations", AUTHORITY_COMMIT)
        cls._git_object(root, "symbolic-ref", "HEAD", "refs/heads/om-research-operations")
        cls._git_object(root, "remote", "add", "origin", "https://github.com/dev091/Project-Om.git")

    @classmethod
    def setUpClass(cls):
        cls._authority_tmp = tempfile.TemporaryDirectory(
            prefix="project-om-brahma-authority-control-"
        )
        cls.authority_root = Path(cls._authority_tmp.name)
        cls._materialize_exact_authority()

    @classmethod
    def tearDownClass(cls):
        cls._authority_tmp.cleanup()

    def setUp(self):
        self.receipt = load_evidence_package(
            ROOT, authority_repository_root=self.authority_root
        )
        self.engine = SafeWaterBrahmaEngine(code_revision=self.receipt.code_revision)
        self.blueprint = self.engine.plan(SafeWaterRequest("REQ:WAT:C53:CONTROL"), self.receipt)

    def _replace_kind(self, kind, **changes):
        quantities = tuple(replace(q, **changes) if q.kind is kind else q
                           for q in self.blueprint.resource_ledger.quantities)
        return ResourceLedger("LEDGER:WAT:C53:ATTACK", self.blueprint.resource_ledger.boundary,
                              quantities, self.receipt.receipt_sha256)

    def _assert_authority_variant_rejected(self, raw: str):
        with tempfile.TemporaryDirectory(
            prefix="project-om-brahma-authority-attack-"
        ) as tmp:
            root = Path(tmp)
            path = root / AUTHORITY_REL
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(raw)
            subprocess.run(("/usr/bin/git", "init", "-q", str(root)), check=True)
            subprocess.run(
                ("/usr/bin/git", "-C", str(root), "config", "user.name", "fixture"),
                check=True,
            )
            subprocess.run(
                ("/usr/bin/git", "-C", str(root), "config", "user.email",
                 "fixture@example.invalid"),
                check=True,
            )
            subprocess.run(
                ("/usr/bin/git", "-C", str(root), "remote", "add", "origin",
                 "https://github.com/dev091/Project-Om.git"),
                check=True,
            )
            subprocess.run(
                ("/usr/bin/git", "-C", str(root), "add", AUTHORITY_REL), check=True
            )
            subprocess.run(
                ("/usr/bin/git", "-C", str(root), "commit", "-q", "-m", "attack"),
                check=True,
            )
            with self.assertRaises((TypeError, ValueError)):
                load_evidence_package(ROOT, authority_repository_root=root)

    def test_cycle57_exact_operations_authority_attacks_reject(self):
        with self.assertRaises(TypeError):
            load_evidence_package(ROOT)  # type: ignore[call-arg]
        valid_raw = (self.authority_root / AUTHORITY_REL).read_text()
        valid = json.loads(valid_raw)
        revoked = json.loads(valid_raw)
        revoked["status"] = "REVOKED"
        self._assert_authority_variant_rejected(
            json.dumps(revoked, sort_keys=True, separators=(",", ":")) + "\n"
        )
        moved = json.loads(valid_raw)
        moved["target"]["revision"] = "a" * 40
        self._assert_authority_variant_rejected(
            json.dumps(moved, sort_keys=True, separators=(",", ":")) + "\n"
        )
        wrong_blob = json.loads(valid_raw)
        first_path = next(iter(wrong_blob["target"]["trusted_path_blobs"]))
        wrong_blob["target"]["trusted_path_blobs"][first_path] = "b" * 40
        self._assert_authority_variant_rejected(
            json.dumps(wrong_blob, sort_keys=True, separators=(",", ":")) + "\n"
        )
        duplicate = valid_raw.replace(
            '{"authority_branch":',
            '{"authority_branch":"om-research-operations","authority_branch":',
            1,
        )
        self._assert_authority_variant_rejected(duplicate)

    def test_cycle58_authority_ref_and_all_executed_dependencies_reject(self):
        subprocess.run(
            ("/usr/bin/git", "-C", str(self.authority_root), "remote", "set-url",
             "origin", "https://example.invalid/forged/Project-Om.git"),
            check=True, stdout=subprocess.PIPE,
        )
        try:
            with self.assertRaises(ValueError):
                load_evidence_package(ROOT, authority_repository_root=self.authority_root)
        finally:
            subprocess.run(
                ("/usr/bin/git", "-C", str(self.authority_root), "remote", "set-url",
                 "origin", "https://github.com/dev091/Project-Om.git"),
                check=True, stdout=subprocess.PIPE,
            )

        subprocess.run(
            ("/usr/bin/git", "-C", str(self.authority_root), "symbolic-ref", "HEAD",
             "refs/heads/master"), check=True,
        )
        subprocess.run(
            ("/usr/bin/git", "-C", str(self.authority_root), "update-ref",
             "refs/heads/master", AUTHORITY_COMMIT), check=True,
        )
        try:
            with self.assertRaises((TypeError, ValueError)):
                load_evidence_package(ROOT, authority_repository_root=self.authority_root)
        finally:
            subprocess.run(
                ("/usr/bin/git", "-C", str(self.authority_root), "symbolic-ref", "HEAD",
                 "refs/heads/om-research-operations"), check=True,
            )

        for relative in TRUSTED_PATHS:
            if not relative.startswith("src/brahma/") or relative.endswith("manifest.v2.json"):
                continue
            path = ROOT / relative
            original = path.read_bytes()
            try:
                path.write_bytes(original + b"\n# Cycle 58 dependency mutation\n")
                with self.subTest(path=relative), self.assertRaises((TypeError, ValueError)):
                    load_evidence_package(ROOT, authority_repository_root=self.authority_root)
            finally:
                path.write_bytes(original)

    def _forge_repository(self, *, physical_scope=False, extra_manifest=False,
                          arbitrary_records=False):
        with tempfile.TemporaryDirectory(prefix="project-om-contract-regression-") as tmp:
            root = Path(tmp)
            tracked = subprocess.run(
                ("/usr/bin/git", "-C", str(ROOT), "ls-files"), check=True,
                capture_output=True, text=True,
            ).stdout.splitlines()
            for rel in tracked:
                target = root / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / rel, target)
            package_path = root / "research/evidence/packages/safe-water-cycle53.v1.json"
            package = json.loads(package_path.read_text())
            if physical_scope:
                package["scope"] = "PHYSICAL_EXECUTION_AUTHORIZED"
                package["physical_execution_authorized"] = True
            if arbitrary_records:
                package["records"] = {
                    "claim_ids": ["CLM:FORGED:ARBITRARY:v1"],
                    "source_ids": ["SRC:FORGED:A:v1", "SRC:FORGED:B:v1", "SRC:FORGED:C:v1"],
                    "assumption_ids": ["ASM:FORGED:ARBITRARY:v1"],
                    "contradiction_ids": ["CTR:FORGED:ARBITRARY:v1"],
                }
                package["pna"]["source_binding_ids"] = package["records"]["source_ids"][:2]
            package_raw = json.dumps(package, sort_keys=True, separators=(",", ":")) + "\n"
            package_path.write_text(package_raw)
            subprocess.run(("/usr/bin/git", "init", "-q", str(root)), check=True)
            subprocess.run(("/usr/bin/git", "-C", str(root), "config", "user.name", "fixture"), check=True)
            subprocess.run(("/usr/bin/git", "-C", str(root), "config", "user.email", "fixture@example.invalid"), check=True)
            if physical_scope or extra_manifest or arbitrary_records:
                subprocess.run(("/usr/bin/git", "-C", str(root), "remote", "add", "origin",
                                "https://github.com/dev091/Project-Om.git"), check=True)
            package_blob = subprocess.run(
                ("/usr/bin/git", "-C", str(root), "hash-object", str(package_path)),
                check=True, capture_output=True, text=True,
            ).stdout.strip()
            manifest_path = root / "src/brahma/evidence_package_manifest.v2.json"
            manifest = json.loads(manifest_path.read_text())
            manifest["package_blob"] = package_blob
            manifest["package_sha256"] = sha256(package_raw.encode()).hexdigest()
            manifest["record_identities"] = package["records"]
            if extra_manifest:
                manifest["physical_execution_authorized"] = True
            manifest_path.write_text(json.dumps(manifest, sort_keys=True, separators=(",", ":")) + "\n")
            subprocess.run(("/usr/bin/git", "-C", str(root), "add", "--all"), check=True)
            subprocess.run(("/usr/bin/git", "-C", str(root), "commit", "-q", "-m", "fixture"), check=True)
            return load_evidence_package(root)

    def test_repository_loader_binds_exact_revision_paths_blobs_bytes_and_ids(self):
        verify_evidence_receipt(self.receipt)
        self.assertEqual(self.receipt.manifest_revision, self.receipt.code_revision)
        self.assertEqual(self.receipt.source_revision, self.receipt.code_revision)
        self.assertEqual(self.receipt.repository, "dev091/Project-Om")
        self.assertEqual(self.receipt.source_body_limit,
                         "EXTERNAL_RESPONSE_BYTES_NOT_AUTHENTICATED")
        self.assertEqual(self.receipt.derived_evidence_state, EvidenceState.FRONTIER)
        self.assertEqual(len(self.receipt.code_blobs), 6)
        self.assertEqual(self.receipt.canonical_repository_origin,
                         "https://github.com/dev091/Project-Om.git")
        self.assertEqual(
            self.receipt.operations_authority_commit,
            subprocess.run(
                ("/usr/bin/git", "-C", str(self.authority_root), "rev-parse", "HEAD"),
                check=True, capture_output=True, text=True,
            ).stdout.strip(),
        )
        self.assertEqual(self.receipt.authorized_basis_revision,
                         "e840dd2bdaf1ecbea5373d3c0aace12e16cbb015")
        self.assertEqual(
            self.receipt.authorized_target_tree,
            "31ce7b89685eab6be600c653fa6e4eea3c64554e",
        )

    def test_valid_blueprint_is_typed_linked_and_digital_only(self):
        self.assertEqual(len(self.blueprint.decomposition_graph), 8)
        self.assertEqual(tuple(n.level for n in self.blueprint.decomposition_graph), tuple(ScaleLevel))
        self.assertEqual(self.blueprint.vishnu_status, "REJECTED")
        self.assertEqual(self.blueprint.mahesh_status, "DIGITAL_ONLY")
        self.assertFalse(self.blueprint.physical_execution)
        self.assertTrue(any(q.status is QuantityStatus.UNKNOWN
                            for q in self.blueprint.resource_ledger.quantities))

    def test_closed_resource_ledger_has_exact_kind_cardinality(self):
        quantities = self.blueprint.resource_ledger.quantities
        self.assertEqual(len(quantities), len(QuantityKind))
        self.assertEqual({q.kind for q in quantities}, set(QuantityKind))

    def test_unknown_device_energy_is_not_coerced_to_zero(self):
        unknown = {q.kind: q for q in self.blueprint.resource_ledger.quantities
                   if q.status is QuantityStatus.UNKNOWN}
        self.assertEqual(set(unknown), {QuantityKind.MINIMUM_ELECTRICITY,
                                       QuantityKind.UPSTREAM_ENERGY})
        self.assertTrue(all(q.value is None and q.label is QuantityLabel.SPECULATION
                            for q in unknown.values()))

    def test_unverified_source_values_are_never_labeled_transcriptions(self):
        source_values = [q for q in self.blueprint.resource_ledger.quantities if q.source_ids]
        self.assertTrue(source_values)
        self.assertTrue(all(q.label is QuantityLabel.UNVERIFIED_SOURCE_VALUE
                            for q in source_values))
        with self.assertRaisesRegex(ValueError, "authenticated source-body bytes"):
            replace(source_values[0], label=QuantityLabel.SOURCE_TRANSCRIPTION)

    def test_every_scale_link_is_receipt_authenticated(self):
        for node in self.blueprint.decomposition_graph:
            self.assertIs(node.authority_receipt, self.receipt)
            self.assertEqual(node.adapter_receipt_sha256, self.receipt.receipt_sha256)
            self.assertEqual(node.source_ids, self.receipt.source_ids)

    def test_provenance_fingerprint_is_content_recomputed(self):
        with self.assertRaisesRegex(ValueError, "fingerprint"):
            replace(self.blueprint, provenance_fingerprint="f" * 64)

    def test_removed_caller_authority_paths_fail_closed(self):
        with self.assertRaises(TypeError):
            EvidencePackageReceipt()
        with self.assertRaises(AttributeError):
            EvidencePackageReceipt._issue()  # type: ignore[attr-defined]
        with self.assertRaisesRegex(ValueError, "caller-supplied"):
            validate_evidence_package(package_bytes=b"caller", pna_report=object())

    def test_all_cycle52_attacks_reject(self):
        receipt = self.receipt
        blueprint = self.blueprint

        def mutate_receipt():
            object.__setattr__(receipt, "derived_evidence_state", EvidenceState.DEMONSTRATED)
            try:
                return self.engine.plan(SafeWaterRequest("REQ:WAT:C53:MUTATE"), receipt)
            finally:
                object.__setattr__(receipt, "derived_evidence_state", EvidenceState.FRONTIER)

        def bad_graph():
            nodes = tuple(SafeWaterNode(
                f"NODE:FORGED:{level.name}", level, "caller assertion", Applicability.APPLICABLE,
                None if i == 0 else f"NODE:FORGED:{tuple(ScaleLevel)[i-1].name}",
                ("CLM:UNRELATED:FORGED",), ("SRC:UNRELATED:FORGED",),
                ("ASM:UNRELATED:FORGED",), ("CTR:UNRELATED:FORGED",),
                receipt.receipt_sha256, receipt,
            ) for i, level in enumerate(ScaleLevel))
            return replace(blueprint, decomposition_graph=nodes)

        def second_ledger():
            other = self.engine.plan(SafeWaterRequest("REQ:WAT:C53:OTHER"), receipt)
            return replace(blueprint, pathways=(blueprint.pathways[0], other.pathways[0]))

        attacks = (
            lambda: DecompositionNode("arbitrary", "molecular", "water"),
            lambda: CandidatePathway("PATH:WAT:BAD", "bad", "unreceipted",
                                     EvidenceState.ENGINEERING_FEASIBLE, estimated_energy_j=-1.0),
            lambda: CandidatePathway("PATH:WAT:NAN", "bad", "unreceipted",
                                     EvidenceState.FRONTIER, estimated_energy_j=float("nan")),
            lambda: BrahmaResearchBlueprint(BrahmaResearchRequest("validate", "water"),
                                             [], [], [], [], [], [],
                                             EvidenceState.ENGINEERING_FEASIBLE, "0" * 64),
            lambda: EvidencePackageReceipt._issue(),  # type: ignore[attr-defined]
            mutate_receipt,
            lambda: validate_evidence_package(pna_report=object()),
            lambda: validate_evidence_package(package_bytes=b"arbitrary"),
            lambda: SafeWaterBrahmaEngine(code_revision="e" * 40).plan(
                SafeWaterRequest("REQ:WAT:C53:REVISION"), receipt),
            lambda: ResourceLedger("LEDGER:BAD:SEMANTICS", blueprint.resource_ledger.boundary,
                                   blueprint.resource_ledger.quantities[:3], receipt.receipt_sha256),
            lambda: ResourceQuantity("QTY:BAD:SOURCE", QuantityKind.INPUT_MASS,
                                     QuantityStatus.KNOWN, Decimal("1"), "g",
                                     blueprint.resource_ledger.boundary.boundary_id,
                                     QuantityLabel.SOURCE_TRANSCRIPTION, "unknown", "reject",
                                     ("SRC:UNRELATED:FAKE",), receipt.source_ids,
                                     receipt.receipt_sha256),
            bad_graph,
            lambda: replace(blueprint, provenance_fingerprint="4" * 64),
            lambda: replace(blueprint, missing_knowledge=("none",)),
            second_ledger,
            lambda: SafeWaterPathway("PATH:WAT:C53:STRINGS", "x", "x", receipt,
                                     blueprint.resource_ledger, "not-a-tuple", "not-a-tuple", 0),
            lambda: replace(blueprint, physical_execution=0),
            lambda: SafeWaterNode("NODE:WAT:C53:AUTO", ScaleLevel.QUANTUM_PHYSICAL_MODEL,
                                  "invented solved state", Applicability.APPLICABLE, None,
                                  receipt.claim_ids, receipt.source_ids, receipt.assumption_ids,
                                  receipt.contradiction_ids, receipt.receipt_sha256, receipt),
            lambda: self._replace_kind(QuantityKind.REACTION_ENTHALPY,
                                       value=Decimal("285.830")),
            lambda: self._replace_kind(QuantityKind.ROUNDING_RESIDUAL,
                                       value=Decimal("999999")),
        )
        for index, attack in enumerate(attacks, 1):
            with self.subTest(index=index), self.assertRaises((TypeError, ValueError, AttributeError)):
                attack()

    def test_all_cycle54_semantic_attacks_reject(self):
        receipt, blueprint = self.receipt, self.blueprint

        def boundary_mutation():
            object.__setattr__(blueprint.resource_ledger.boundary,
                               "physical_device_present", True)
            try:
                return replace(blueprint)
            finally:
                object.__setattr__(blueprint.resource_ledger.boundary,
                                   "physical_device_present", False)

        def pathway_physical():
            object.__setattr__(blueprint.pathways[0], "physical_execution", True)
            try:
                fingerprint = _blueprint_fingerprint(
                    blueprint.request, blueprint.decomposition_graph, blueprint.pathways,
                    blueprint.resource_ledger, receipt,
                )
                return replace(blueprint, provenance_fingerprint=fingerprint)
            finally:
                object.__setattr__(blueprint.pathways[0], "physical_execution", False)

        def pathway_grade():
            object.__setattr__(blueprint.pathways[0], "evidence_state", EvidenceState.DEMONSTRATED)
            try:
                return replace(blueprint)
            finally:
                object.__setattr__(blueprint.pathways[0], "evidence_state", EvidenceState.FRONTIER)

        def node_grade():
            node = blueprint.decomposition_graph[0]
            object.__setattr__(node, "evidence_state", EvidenceState.DEMONSTRATED)
            try:
                return replace(blueprint)
            finally:
                object.__setattr__(node, "evidence_state", EvidenceState.FRONTIER)

        def request_physical():
            object.__setattr__(blueprint.request, "physical_execution", True)
            try:
                fingerprint = _blueprint_fingerprint(
                    blueprint.request, blueprint.decomposition_graph, blueprint.pathways,
                    blueprint.resource_ledger, receipt,
                )
                return replace(blueprint, provenance_fingerprint=fingerprint)
            finally:
                object.__setattr__(blueprint.request, "physical_execution", False)

        def resource_epistemics():
            quantity = blueprint.resource_ledger.quantities[5]
            old_uncertainty, old_falsifier = quantity.uncertainty, quantity.falsifier
            object.__setattr__(quantity, "uncertainty", "exact and fully authenticated")
            object.__setattr__(quantity, "falsifier", "none")
            try:
                return replace(blueprint)
            finally:
                object.__setattr__(quantity, "uncertainty", old_uncertainty)
                object.__setattr__(quantity, "falsifier", old_falsifier)

        attacks = (
            lambda: self._forge_repository(),
            lambda: self._forge_repository(physical_scope=True),
            lambda: self._forge_repository(extra_manifest=True),
            lambda: self._forge_repository(arbitrary_records=True),
            boundary_mutation,
            pathway_physical,
            pathway_grade,
            node_grade,
            request_physical,
            resource_epistemics,
        )
        for index, attack in enumerate(attacks, 1):
            with self.subTest(index=index), self.assertRaises((TypeError, ValueError)):
                attack()


if __name__ == "__main__":
    unittest.main()
