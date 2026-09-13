"""Cycle 53 repository-backed safe-water contract and semantic regressions."""

from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from src.brahma.evidence_adapter import (
    EvidencePackageReceipt, load_evidence_package, local_comparison_tuple,
    validate_evidence_package,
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
    "20260912T185656Z-pr22-b01-b04-remediation.json"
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
    "src/council/trusted_pr_observation.py",
)
TRUST_ANCHOR = "1522450e30dde7a07b91fbb2e34d9bc9e1212ee4"
AUTHORITY_COMMIT = ""
AUTHORITY_TREE = ""
AUTHORITY_BLOB = ""


class BrahmaSafeWaterContractTests(unittest.TestCase):
    @staticmethod
    def _git_object(root, *args, input_text=None):
        result = subprocess.run(
            ("/usr/bin/git", "-C", str(root), *args), input=input_text,
            check=False, capture_output=True, text=True,
        )
        if result.returncode:
            raise RuntimeError(result.stderr.strip())
        return result.stdout.strip()

    @classmethod
    def _materialize_exact_authority(cls):
        """Materialize an authority descendant selecting this exact candidate HEAD."""

        global AUTHORITY_COMMIT, AUTHORITY_TREE, AUTHORITY_BLOB
        root = cls.authority_root
        subprocess.run(("/usr/bin/git", "init", "-q", str(root)), check=True)
        cls._git_object(root, "config", "user.name", "cycle61-authority-fixture")
        cls._git_object(root, "config", "user.email", "fixture@example.invalid")
        anchor_tree_body = "".join([
            "040000 tree 77a2019b0210b26c2eb4aee233baca2e9785d079\t.github\n",
            "100644 blob b91a2e97a810c1d27e7a762824b13ff573535266\tREADME.md\n",
            "040000 tree b2b44ae9252b506381828f600253df5129944032\tagents\n",
            "040000 tree f36042e34003b040799179c33b8fbb0cdb98d286\tbenchmarks\n",
            "040000 tree 974729dbe6b56ebcec0f06d5b6df4d699ea1e786\tdocs\n",
            "100644 blob e86080144b53bafe68e225dcfdc500b960fca6d5\trender.yaml\n",
            "100644 blob 7656d7b21d8eec8fe452fede6681ae02b668815a\trequirements.txt\n",
            "040000 tree 544f54c73d49ff929478ea60f7bd7736236967d7\tresearch\n",
            "040000 tree 255bf6f37da3aa47fded1e54b678899c55bf6ad7\tskills\n",
            "040000 tree 0c258c92b960d58637590ce468272eab26c3f23f\tsrc\n",
            "040000 tree 92200191f4cc677e361f5e516a102f5ebbc07498\ttests\n",
            "040000 tree d3223adc9dff478939b7ba1d11b8d49020f8076c\tvalidation\n",
        ])
        assert cls._git_object(
            root, "mktree", "--missing", input_text=anchor_tree_body
        ) == "26d9f74faf5326df6e288a374d0a927a9662d6c7"
        anchor = (
            "tree 26d9f74faf5326df6e288a374d0a927a9662d6c7\n"
            "parent 98b2ce3ef9210ecc11bddcfd3f474df145c00d87\n"
            "author Rahul Dev Verseya <74716369+dev091@users.noreply.github.com> 1789240430 -0400\n"
            "committer Rahul Dev Verseya <74716369+dev091@users.noreply.github.com> 1789240430 -0400\n\n"
            "ops: reject PR 18 Safety and start remediation"
        )
        actual_anchor = cls._git_object(
            root, "hash-object", "-t", "commit", "-w", "--stdin", input_text=anchor
        )
        assert actual_anchor == TRUST_ANCHOR

        head = cls._git_object(ROOT, "rev-parse", "HEAD")
        tree = cls._git_object(ROOT, "rev-parse", "HEAD^{tree}")
        parent = cls._git_object(ROOT, "rev-parse", "HEAD^")
        trusted = {
            path: cls._git_object(ROOT, "rev-parse", f"{head}:{path}")
            for path in TRUSTED_PATHS
        }
        authority = {
            "authority_branch": "om-research-operations",
            "disposition": "CANDIDATE_ONLY",
            "issued_from_checkpoint": TRUST_ANCHOR,
            "repository": "dev091/Project-Om",
            "schema_version": "project-om.brahma-water-authority.v1",
            "status": "AUTHORIZED_FOR_INDEPENDENT_REVIEW",
            "target": {"parent": parent, "pull_request": 22, "revision": head,
                       "tree": tree, "trusted_path_blobs": trusted},
            "task_id": "phase1-brahma-water-contract-7/ai_for_science::computational_scientist",
        }
        path = root / AUTHORITY_REL
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(authority, sort_keys=True, separators=(",", ":")) + "\n")
        AUTHORITY_BLOB = cls._git_object(root, "hash-object", "-w", str(path))
        cls._git_object(root, "add", AUTHORITY_REL)
        AUTHORITY_TREE = cls._git_object(root, "write-tree")
        AUTHORITY_COMMIT = cls._git_object(
            root, "commit-tree", AUTHORITY_TREE, "-p", TRUST_ANCHOR,
            input_text="ops: authorize exact PR22 remediation candidate\n",
        )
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
        self.blueprint = self.engine.plan_unverified(
            SafeWaterRequest("REQ:WAT:C53:CONTROL"), self.receipt
        )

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
        duplicate = valid_raw.replace(
            '{"authority_branch":',
            '{"authority_branch":"om-research-operations","authority_branch":',
            1,
        )
        self._assert_authority_variant_rejected(duplicate)

    def test_cycle63_historical_local_pr_claim_is_excluded_from_comparison(self):
        control = local_comparison_tuple(self.receipt)
        self.assertNotIn("pull_request", control)
        self.assertNotIn("local_authority_pull_request_claim", control)
        self.assertEqual(self.receipt.local_authority_pull_request_claim, 22)
        self.assertEqual(control["authentication_state"],
                         "LOCAL_CONSISTENCY_PENDING_REMOTE_AUTH")
        self.assertNotEqual(control["authentication_state"], "PASS")
        self.assertEqual(len(control["trusted_paths"]), len(TRUSTED_PATHS))
        for binding in control["trusted_paths"].values():
            self.assertEqual(set(binding), {"blob", "mode"})
            self.assertIn(binding["mode"], {"100644", "100755"})

    def test_cycle63_caller_cannot_promote_local_receipt_status(self):
        receipt = self.receipt
        object.__setattr__(receipt, "authentication_state", "REMOTE_AUTHENTICATED")
        try:
            with self.assertRaisesRegex(ValueError, "cannot claim remote authentication"):
                verify_evidence_receipt(receipt)
        finally:
            object.__setattr__(
                receipt, "authentication_state", "LOCAL_CONSISTENCY_PENDING_REMOTE_AUTH"
            )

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

    def test_cycle61_external_target_git_config_and_file_mode_attacks_reject(self):
        rewrite_key = "url.https://example.invalid/intercept/.insteadOf"
        for repository in (self.authority_root, ROOT):
            subprocess.run(
                ("/usr/bin/git", "-C", str(repository), "config", "--local", "--add",
                 rewrite_key, "https://github.com/"), check=True,
            )
            try:
                with self.subTest(repository=str(repository)), self.assertRaises(ValueError):
                    load_evidence_package(
                        ROOT, authority_repository_root=self.authority_root
                    )
            finally:
                subprocess.run(
                    ("/usr/bin/git", "-C", str(repository), "config", "--local",
                     "--unset-all", rewrite_key), check=False,
                )

        target = ROOT / "src/brahma/schemas.py"
        original = target.read_bytes()
        with tempfile.TemporaryDirectory(prefix="project-om-c61-external-") as tmp:
            external = Path(tmp) / "schemas.py"
            external.write_bytes(original)
            target.unlink()
            target.symlink_to(external)
            try:
                with self.assertRaises(ValueError):
                    load_evidence_package(
                        ROOT, authority_repository_root=self.authority_root
                    )
            finally:
                target.unlink()
                target.write_bytes(original)

        with tempfile.TemporaryDirectory(prefix="project-om-c61-sibling-") as tmp:
            sibling = Path(tmp)
            subprocess.run(("/usr/bin/git", "init", "-q", str(sibling)), check=True)
            self._git_object(sibling, "config", "user.name", "cycle61-sibling-fixture")
            self._git_object(sibling, "config", "user.email", "fixture@example.invalid")
            alternate = sibling / ".git/objects/info/alternates"
            alternate.parent.mkdir(parents=True, exist_ok=True)
            alternate.write_text(str((ROOT / ".git/objects").resolve()) + "\n")
            tree = self._git_object(ROOT, "rev-parse", "HEAD^{tree}")
            parent = self._git_object(ROOT, "rev-parse", "HEAD^")
            self._git_object(sibling, "read-tree", tree)
            self._git_object(sibling, "checkout-index", "-a", "-f")
            commit = self._git_object(
                sibling, "commit-tree", tree, "-p", parent,
                input_text="unauthorized Cycle 61 same-tree sibling\n",
            )
            self._git_object(sibling, "update-ref", "HEAD", commit)
            self._git_object(sibling, "remote", "add", "origin",
                             "https://github.com/dev091/Project-Om.git")
            sibling_receipt = load_evidence_package(
                sibling, authority_repository_root=self.authority_root
            )
            self.assertEqual(
                sibling_receipt.authentication_state,
                "LOCAL_CONSISTENCY_PENDING_REMOTE_AUTH",
            )
            self.assertNotEqual(sibling_receipt.authentication_state, "PASS")
            self.assertNotIn(
                "pull_request", local_comparison_tuple(sibling_receipt)
            )

        verify_evidence_receipt(self.receipt)

    def test_cycle62_descriptor_relative_target_and_authority_paths_reject(self):
        def must_reject():
            with self.assertRaises(ValueError):
                load_evidence_package(ROOT, authority_repository_root=self.authority_root)

        target = ROOT / "src/brahma/resources.py"
        target_mode = target.stat().st_mode
        try:
            target.chmod(target_mode | 0o111)
            must_reject()
        finally:
            target.chmod(target_mode)

        authority = self.authority_root / AUTHORITY_REL
        authority_mode = authority.stat().st_mode
        try:
            authority.chmod(authority_mode | 0o111)
            must_reject()
        finally:
            authority.chmod(authority_mode)

        target_backup = target.with_name("resources.py.cycle62-real")
        target.rename(target_backup)
        target.symlink_to(target_backup.name)
        try:
            must_reject()
        finally:
            target.unlink()
            target_backup.rename(target)

        package_parent = ROOT / "research/evidence/packages"
        package_backup = package_parent.with_name("packages.cycle62-real")
        package_parent.rename(package_backup)
        package_parent.symlink_to(package_backup.name, target_is_directory=True)
        try:
            must_reject()
        finally:
            package_parent.unlink()
            package_backup.rename(package_parent)

        authority_parent = authority.parent
        authority_backup = authority_parent.with_name("authorities.cycle62-real")
        authority_parent.rename(authority_backup)
        authority_parent.symlink_to(authority_backup.name, target_is_directory=True)
        try:
            must_reject()
        finally:
            authority_parent.unlink()
            authority_backup.rename(authority_parent)

        manifest = ROOT / "src/brahma/evidence_package_manifest.v2.json"
        manifest_backup = manifest.with_name("evidence_package_manifest.v2.json.cycle62-real")
        manifest.rename(manifest_backup)
        manifest.mkdir()
        try:
            must_reject()
        finally:
            manifest.rmdir()
            manifest_backup.rename(manifest)

        with tempfile.TemporaryDirectory(prefix="project-om-c62-root-link-") as tmp:
            linked_root = Path(tmp) / "linked-root"
            linked_root.symlink_to(ROOT, target_is_directory=True)
            with self.assertRaises(ValueError):
                load_evidence_package(
                    linked_root, authority_repository_root=self.authority_root
                )

        self.assertEqual(
            self.receipt.authentication_state,
            "LOCAL_CONSISTENCY_PENDING_REMOTE_AUTH",
        )
        self.assertNotIn("REMOTE_AUTHENTICATED", self.receipt.authentication_state)
        self.assertNotEqual(self.receipt.authentication_state, "PASS")
        verify_evidence_receipt(self.receipt)

    def test_cycle62_open_descriptor_detects_path_swap(self):
        manifest = ROOT / "src/brahma/evidence_package_manifest.v2.json"
        moved = manifest.with_name("evidence_package_manifest.v2.json.cycle62-open")
        original_read = os.read
        swapped = False

        def swap_after_open(descriptor, size):
            nonlocal swapped
            data = original_read(descriptor, size)
            try:
                opened_path = os.readlink(f"/proc/self/fd/{descriptor}")
            except OSError:
                opened_path = ""
            if not swapped and opened_path == str(manifest):
                manifest.rename(moved)
                manifest.write_bytes(moved.read_bytes())
                swapped = True
            return data

        try:
            with patch("src.brahma.evidence_adapter.os.read", side_effect=swap_after_open):
                with self.assertRaisesRegex(ValueError, "changed"):
                    load_evidence_package(
                        ROOT, authority_repository_root=self.authority_root
                    )
            self.assertTrue(swapped)
        finally:
            if moved.exists():
                manifest.unlink(missing_ok=True)
                moved.rename(manifest)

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
                         "c4e7964ff6f9f120e3d10a5eeb5e2b80122e3a6e")
        self.assertEqual(self.receipt.authorized_target_revision,
                         subprocess.run(
                             ("/usr/bin/git", "-C", str(ROOT), "rev-parse", "HEAD"),
                             check=True, capture_output=True, text=True,
                         ).stdout.strip())
        self.assertEqual(self.receipt.local_authority_pull_request_claim, 22)
        self.assertEqual(
            self.receipt.authorized_target_tree,
            subprocess.run(
                ("/usr/bin/git", "-C", str(ROOT), "rev-parse", "HEAD^{tree}"),
                check=True, capture_output=True, text=True,
            ).stdout.strip(),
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
                return self.engine.plan_unverified(
                    SafeWaterRequest("REQ:WAT:C53:MUTATE"), receipt
                )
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
            other = self.engine.plan_unverified(
                SafeWaterRequest("REQ:WAT:C53:OTHER"), receipt
            )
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
            lambda: SafeWaterBrahmaEngine(code_revision="e" * 40).plan_unverified(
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
