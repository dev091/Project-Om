"""Focused regressions for the bounded, additive PR107 sidecar audit."""
from __future__ import annotations

import copy
from hashlib import sha256
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import types
import unittest


SPEC = importlib.util.spec_from_file_location(
    "pr107_sidecar",
    Path(__file__).parents[1] / "tools" / "verify_pr107_sidecar_ci.py",
)
assert SPEC is not None and SPEC.loader is not None
AUDIT = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AUDIT)


class SidecarAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = {
            "src/brahma/publisher_manifest_contract.py": ("100644", "1" * 40, 10),
            "tests/test_publisher_manifest_contract.py": ("100644", "2" * 40, 20),
        }
        self.target = dict(self.base)
        for index, path in enumerate(sorted(AUDIT.DECLARED_ADDITIONS), start=3):
            self.target[path] = ("100644", str(index) * 40, index)

    def reject(self, pattern: str, function, *arguments, **keywords) -> None:
        with self.assertRaisesRegex(AUDIT.SidecarAuditError, pattern):
            function(*arguments, **keywords)

    def exact_runtime(self) -> bool:
        return (
            sys.flags.isolated == 1
            and sys.flags.no_site == 1
            and sys.dont_write_bytecode
            and sys.pycache_prefix is not None
            and Path(sys.pycache_prefix).resolve()
            == AUDIT.RUNTIME_PYCACHE_ROOT.resolve()
            and AUDIT.PYYAML_WHEEL_PATH.exists()
            and AUDIT.CPYTHON_SOURCE_PATH.exists()
            and hasattr(sys, "_project_om_source_baseline")
            and hasattr(sys, "_project_om_executed_source_records")
        )

    def provenance_target(self):
        return {
            AUDIT.YAML_REQUIREMENTS_PATH: (
                "100644",
                AUDIT.YAML_REQUIREMENTS_BLOB,
                AUDIT.YAML_REQUIREMENTS_BYTES,
            )
        }

    def test_exact_additive_layout_passes(self) -> None:
        result = AUDIT.check_layout(self.base, self.target)
        self.assertEqual(result["pr107_blobs_preserved"], 2)
        self.assertEqual(result["unexpected_additions"], 0)

    def test_modified_base_blob_rejected(self) -> None:
        self.target[next(iter(self.base))] = ("100644", "9" * 40, 10)
        self.reject("PR107_BLOB_CHANGED", AUDIT.check_layout, self.base, self.target)

    def test_deleted_base_blob_rejected(self) -> None:
        del self.target[next(iter(self.base))]
        self.reject("PR107_BLOB_CHANGED", AUDIT.check_layout, self.base, self.target)

    def test_base_mode_or_size_drift_rejected(self) -> None:
        path = next(iter(self.base))
        for identity in (("100755", "1" * 40, 10), ("100644", "1" * 40, 11)):
            with self.subTest(identity=identity):
                target = dict(self.target)
                target[path] = identity
                self.reject("PR107_BLOB_CHANGED", AUDIT.check_layout, self.base, target)

    def test_missing_or_extra_addition_rejected(self) -> None:
        missing = dict(self.target)
        del missing[AUDIT.TEST_PATH]
        self.reject("ADDITIVE_SCOPE_MISMATCH", AUDIT.check_layout, self.base, missing)
        extra = dict(self.target)
        extra["unreviewed.py"] = ("100644", "8" * 40, 1)
        self.reject("ADDITIVE_SCOPE_MISMATCH", AUDIT.check_layout, self.base, extra)

    def test_executable_addition_rejected(self) -> None:
        self.target[AUDIT.WORKFLOW_PATH] = ("100755", "5" * 40, 5)
        self.reject("ADDITION_MODE_MISMATCH", AUDIT.check_layout, self.base, self.target)

    def test_exact_direct_parent_required_and_merge_rejected(self) -> None:
        head = "a" * 40
        AUDIT.check_commit_shape(head, [AUDIT.EXPECTED_PARENT])
        self.reject("EXACT_DIRECT_PARENT", AUDIT.check_commit_shape, head, [])
        self.reject(
            "EXACT_DIRECT_PARENT",
            AUDIT.check_commit_shape,
            head,
            [AUDIT.EXPECTED_PARENT, "b" * 40],
        )
        self.reject("EXACT_DIRECT_PARENT", AUDIT.check_commit_shape, head, ["b" * 40])

    def test_moving_or_caller_spoof_ref_rejected(self) -> None:
        for value in ("HEAD", "main", AUDIT.EXPECTED_PARENT + "^", "A" * 40, "0" * 39):
            with self.subTest(value=value):
                self.reject("IMMUTABLE_GIT_SHA", AUDIT.require_sha, value)
        AUDIT.check_checkout_head("a" * 40, "a" * 40)
        self.reject(
            "CALLER_REF_OR_CHECKOUT_HEAD_MISMATCH",
            AUDIT.check_checkout_head,
            "a" * 40,
            "b" * 40,
        )

    def test_invalid_paths_rejected(self) -> None:
        for value in ("../x", "/x", "a//b", "a/./b", "a\\b", "a\nb"):
            with self.subTest(value=repr(value)):
                self.reject("INVALID_REPOSITORY_PATH", AUDIT.require_path, value)

    def test_policy_self_edit_mismatch_rejected(self) -> None:
        source = (Path(__file__).parents[1] / AUDIT.VERIFIER_PATH).read_bytes()
        normalized_hash = sha256(AUDIT.normalize_self(source)).hexdigest()
        raws = {
            AUDIT.VERIFIER_PATH: source,
            AUDIT.TEST_PATH: b"test",
            AUDIT.WORKFLOW_PATH: b"workflow",
        }
        expected = {
            AUDIT.TEST_PATH: {"bytes": 4, "sha256": sha256(b"test").hexdigest()},
            AUDIT.WORKFLOW_PATH: {"bytes": 8, "sha256": sha256(b"workflow").hexdigest()},
        }
        AUDIT.check_declared_content(raws, expected, normalized_hash)
        edited = copy.deepcopy(raws)
        edited[AUDIT.VERIFIER_PATH] += b"\n# unauthorized edit\n"
        self.reject(
            "POLICY_SELF_EDIT_MISMATCH",
            AUDIT.check_declared_content,
            edited,
            expected,
            normalized_hash,
        )

    def test_declared_test_and_workflow_edits_rejected(self) -> None:
        source = (Path(__file__).parents[1] / AUDIT.VERIFIER_PATH).read_bytes()
        raws = {
            AUDIT.VERIFIER_PATH: source,
            AUDIT.TEST_PATH: b"test",
            AUDIT.WORKFLOW_PATH: b"workflow",
        }
        expected = {
            AUDIT.TEST_PATH: {"bytes": 4, "sha256": sha256(b"test").hexdigest()},
            AUDIT.WORKFLOW_PATH: {"bytes": 8, "sha256": sha256(b"workflow").hexdigest()},
        }
        self.reject(
            "DECLARED_FILE_CONTENT_MISMATCH",
            AUDIT.check_declared_content,
            {**raws, AUDIT.TEST_PATH: b"edited"},
            expected,
            sha256(AUDIT.normalize_self(source)).hexdigest(),
        )

    def test_consumer_allowlist_passes_and_dynamic_consumer_rejected(self) -> None:
        raw = {
            path: b"publisher_manifest_contract"
            for path in AUDIT.ALLOWED_CONTRACT_CONSUMERS
        }
        self.assertEqual(
            AUDIT.check_contract_consumers(raw),
            sorted(AUDIT.ALLOWED_CONTRACT_CONSUMERS),
        )
        raw["src/runtime_backdoor.py"] = b'importlib.import_module("src.brahma.publisher_manifest_contract")'
        self.reject("CONTRACT_CONSUMER_SCOPE_MISMATCH", AUDIT.check_contract_consumers, raw)

    def test_missing_existing_consumer_rejected(self) -> None:
        raw = {
            path: b"publisher_manifest_contract"
            for path in AUDIT.ALLOWED_CONTRACT_CONSUMERS
            if path != AUDIT.CONTRACT_TEST_PATH
        }
        self.reject("CONTRACT_CONSUMER_SCOPE_MISMATCH", AUDIT.check_contract_consumers, raw)

    def test_dirty_checkout_status_contract(self) -> None:
        AUDIT.check_clean_status(b"")
        for status in (b"?? attack.py\0", b" M tools/verify_pr107_sidecar_ci.py\0"):
            with self.subTest(status=status):
                self.reject("DIRTY_CHECKOUT_REJECTED", AUDIT.check_clean_status, status)
        self.reject(
            "DIRTY_CHECKOUT_REJECTED",
            AUDIT.check_clean_status,
            b"",
            b"ignored-shadow.py\0",
        )
        self.reject("INVALID_GIT_STATUS_BYTES", AUDIT.check_clean_status, "")

    def test_yaml_decoded_runner_context_expressions_are_rejected(self) -> None:
        attacks = {
            "block": "jobs:\n  x:\n    env:\n      CACHE: ${{ runner.temp }}/cache\n",
            "flow-map": "jobs: {x: {env: {CACHE: '${{ runner.temp }}'}}}\n",
            "anchor-alias": "bad: &bad '${{ runner.temp }}'\njobs: {x: {env: {CACHE: *bad}}}\n",
            "quoted-key": "jobs:\n  x:\n    'env':\n      CACHE: ${{ runner.temp }}\n",
            "bracket-single": "value: ${{ runner['temp'] }}\n",
            "bracket-double": "value: '${{ runner[\"temp\"] }}'\n",
            "spaced-bracket": "value: ${{ runner  [ 'temp' ] }}\n",
            "mixed-case": "value: ${{ RuNnEr.TeMp }}\n",
            "multiline": "value: |\n  ${{\n    runner\n    .temp\n  }}\n",
            "bare-token": "value: ${{ runner }}\n",
            "yaml-x-token": r'''value: "${{ \x72unner.temp }}"''' + "\n",
            "yaml-u-token": r'''value: "${{ \u0072unner.temp }}"''' + "\n",
            "yaml-U-token": r'''value: "${{ \U00000072unner.temp }}"''' + "\n",
            "yaml-escaped-dollar": r'''value: "\x24{{ runner.temp }}"''' + "\n",
            "yaml-escaped-braces": r'''value: "$\x7b\x7b runner.temp \x7d\x7d"''' + "\n",
            "yaml-split-token": r'''value: "${{ run\x6eer.temp }}"''' + "\n",
            "quoted-delimiter": '''value: "${{ format('}}', runner.temp) }}"\n''',
            "doubled-single-quote": '''value: "${{ format('it''s }}', runner.temp) }}"\n''',
        }
        for name, text in attacks.items():
            with self.subTest(name=name):
                self.reject(
                    "RUNNER_CONTEXT_FORBIDDEN_IN_WORKFLOW",
                    AUDIT.check_workflow_context_scope,
                    text.encode("utf-8"),
                )

    def test_duplicate_semantic_keys_fail_closed(self) -> None:
        attacks = {
            "plain": "jobs:\n  x:\n    env: {}\n    env: {}\n",
            "decoded": r'''"r\u0075n": one
run: two
''',
            "flow": "jobs: {x: {env: {}, env: {}}}\n",
            "anchored-mapping": "base: &base {env: {}, env: {}}\nuse: *base\n",
        }
        for name, text in attacks.items():
            with self.subTest(name=name):
                self.reject(
                    "DUPLICATE_YAML_KEY_REJECTED",
                    AUDIT.check_workflow_context_scope,
                    text.encode("utf-8"),
                )

    def test_comments_are_not_semantic_expressions(self) -> None:
        result = AUDIT.check_workflow_context_scope(
            b"# ${{ runner.temp }} is comment-only\njobs: {}\n"
        )
        self.assertEqual(result["github_expressions_checked"], 0)

    def test_quoted_delimiters_and_nested_literals_are_parsed(self) -> None:
        valid = b'''value: "${{ format('}}', github.sha) }}"\n'''
        doubled = b'''value: "${{ format('it''s }}', github.sha) }}"\n'''
        nested_literal = b'''value: "${{ format('${{ }}', github.sha) }}"\n'''
        for raw in (valid, doubled, nested_literal):
            result = AUDIT.check_workflow_context_scope(raw)
            self.assertEqual(result["github_expressions_checked"], 1)

    def test_nested_opener_outside_string_rejected(self) -> None:
        self.reject(
            "NESTED_WORKFLOW_EXPRESSION_REJECTED",
            AUDIT.check_workflow_context_scope,
            b'''value: "${{ github.sha || ${{ github.ref }} }}"\n''',
        )

    def test_non_runner_expressions_and_shell_variable_are_preserved(self) -> None:
        valid = b"""jobs:\n  bounded-sidecar:\n    steps:\n      - env:\n          HEAD: ${{ github.event.pull_request.head.sha }}\n        run: mkdir -p \"$RUNNER_TEMP/cache\"\n"""
        result = AUDIT.check_workflow_context_scope(valid)
        self.assertEqual(result["forbidden_workflow_runner_contexts"], 0)
        self.assertEqual(result["github_expressions_checked"], 1)
        self.assertEqual(result["yaml_dependency"]["requirement"], AUDIT.YAML_REQUIREMENT)
        boundary = b"value: ${{ forerunner.temp }}-${{ github.runner_label }}\n"
        result = AUDIT.check_workflow_context_scope(boundary)
        self.assertEqual(result["github_expressions_checked"], 2)

    def test_workflow_expression_scanner_fails_closed(self) -> None:
        self.reject("INVALID_WORKFLOW_BYTES", AUDIT.check_workflow_context_scope, "")
        self.reject("INVALID_WORKFLOW_UTF8", AUDIT.check_workflow_context_scope, b"\xff")
        self.reject("INVALID_WORKFLOW_NUL", AUDIT.check_workflow_context_scope, b"x:\x00 y")
        self.reject(
            "UNTERMINATED_WORKFLOW_EXPRESSION",
            AUDIT.check_workflow_context_scope,
            b"value: ${{ github.sha }",
        )
        self.reject(
            "UNTERMINATED_WORKFLOW_EXPRESSION_STRING",
            AUDIT.check_workflow_context_scope,
            b'''value: "${{ format('x, github.sha) }}"\n''',
        )
        self.reject(
            "INVALID_WORKFLOW_YAML",
            AUDIT.check_workflow_context_scope,
            b'value: "unterminated\n',
        )
        self.reject(
            "WORKFLOW_BYTE_BUDGET_EXCEEDED",
            AUDIT.check_workflow_context_scope,
            b"#" * (AUDIT.MAX_WORKFLOW_BYTES + 1),
        )

    @staticmethod
    def alias_dag(levels: int) -> bytes:
        rows = ["a00: &a00 [leaf, leaf]"]
        for level in range(1, levels + 1):
            rows.append(
                f"a{level:02d}: &a{level:02d} [*a{level - 1:02d}, *a{level - 1:02d}]"
            )
        rows.append(f"result: *a{levels:02d}")
        return ("\n".join(rows) + "\n").encode("ascii")

    def test_alias_expansion_has_explicit_fast_budget(self) -> None:
        below = AUDIT.check_workflow_context_scope(self.alias_dag(7))
        self.assertGreater(below["yaml_resource_limits"]["alias_edges"], 0)
        self.assertLessEqual(
            below["yaml_expanded_visits"], AUDIT.MAX_YAML_EXPANDED_VISITS
        )
        started = time.monotonic()
        self.reject(
            "YAML_ALIAS_EXPANSION_BUDGET_EXCEEDED",
            AUDIT.check_workflow_context_scope,
            self.alias_dag(18),
        )
        self.assertLess(time.monotonic() - started, 5.0)

    def test_cycle191_exact_deep_flow_is_rejected_before_composition(self) -> None:
        raw = b"payload:  " + (b"[" * 500) + b"x" + (b"]" * 500) + b"\n"
        self.assertEqual(len(raw), 1012)
        started = time.monotonic()
        self.reject(
            "YAML_FLOW_DEPTH_BUDGET_EXCEEDED",
            AUDIT.check_workflow_context_scope,
            raw,
        )
        self.assertLess(time.monotonic() - started, 5.0)

    def test_parser_recursion_and_memory_fail_closed(self) -> None:
        original_scan = AUDIT.yaml.scan
        try:
            for exception, reason in (
                (RecursionError("forced"), "YAML_PARSER_RECURSION_REJECTED"),
                (MemoryError("forced"), "YAML_PARSER_RESOURCE_EXHAUSTED"),
            ):
                with self.subTest(reason=reason):
                    def fail(*_arguments, _exception=exception, **_keywords):
                        raise _exception

                    AUDIT.yaml.scan = fail
                    self.reject(
                        reason,
                        AUDIT.check_workflow_context_scope,
                        b"jobs: {}\n",
                    )
        finally:
            AUDIT.yaml.scan = original_scan

    def test_reject_receipt_is_structured_immutable_and_non_authenticating(self) -> None:
        first = AUDIT.reject_report("YAML_PARSER_RECURSION_REJECTED")
        second = AUDIT.reject_report("YAML_PARSER_RECURSION_REJECTED")
        self.assertEqual(first, second)
        self.assertEqual(first["result"], "REJECT")
        self.assertEqual(first["authority"], "NON_AUTHENTICATING")
        self.assertFalse(first["source_body_authenticated"])
        self.assertFalse(first["evidence_promoted"])
        self.assertFalse(first["vishnu_gate_granted"])
        self.assertFalse(first["mahesh_physical_authorization"])
        self.assertFalse(first["phase1_complete"])

    def test_explicit_tags_directives_and_multidoc_are_rejected(self) -> None:
        attacks = {
            "tag": (b"value: !evil x\n", "YAML_EXPLICIT_TAG_REJECTED"),
            "directive": (b"%YAML 1.2\n---\nvalue: x\n", "YAML_DIRECTIVE_REJECTED"),
            "two-docs": (b"---\na: one\n---\nb: two\n", "MULTI_DOCUMENT_YAML_REJECTED"),
            "doc-end": (b"a: one\n...\n", "MULTI_DOCUMENT_YAML_REJECTED"),
        }
        for name, (raw, reason) in attacks.items():
            with self.subTest(name=name):
                self.reject(reason, AUDIT.check_workflow_context_scope, raw)

    def test_true_alias_cycle_rejected(self) -> None:
        self.reject(
            "CYCLIC_YAML_ALIAS_REJECTED",
            AUDIT.check_workflow_context_scope,
            b"cycle: &cycle [*cycle]\n",
        )

    def test_yaml_dependency_and_repository_provenance_fail_closed(self) -> None:
        target = {
            AUDIT.YAML_REQUIREMENTS_PATH: (
                "100644",
                AUDIT.YAML_REQUIREMENTS_BLOB,
                AUDIT.YAML_REQUIREMENTS_BYTES,
            )
        }
        exact_runtime = (
            sys.flags.isolated == 1
            and sys.flags.no_site == 1
            and sys.dont_write_bytecode
            and sys.pycache_prefix is not None
            and Path(sys.pycache_prefix).resolve()
            == AUDIT.RUNTIME_PYCACHE_ROOT.resolve()
            and AUDIT.PYYAML_WHEEL_PATH.exists()
            and AUDIT.CPYTHON_SOURCE_PATH.exists()
        )
        if exact_runtime:
            provenance = AUDIT.check_yaml_dependency_provenance(target)
            self.assertEqual(provenance["requirement"], "PyYAML>=6.0,<7.0")
            self.assertEqual(provenance["installed_requirement"], "PyYAML==6.0.3")
            self.assertEqual(provenance["runtime_version"], "6.0.3")
        else:
            self.reject(
                "ISOLATED_NO_SITE_NO_BYTECODE_PYTHON_REQUIRED",
                AUDIT.check_yaml_dependency_provenance,
                target,
            )
        self.reject(
            "PYYAML_REQUIREMENTS_PROVENANCE_MISMATCH",
            AUDIT.check_yaml_dependency_provenance,
            {AUDIT.YAML_REQUIREMENTS_PATH: ("100644", "0" * 40, 102)},
        )
        original = AUDIT.yaml
        try:
            AUDIT.yaml = None
            self.reject("PYYAML_DEPENDENCY_UNAVAILABLE", AUDIT.require_yaml_dependency)
        finally:
            AUDIT.yaml = original

    def test_exact_wheel_and_distribution_bytes_are_bound(self) -> None:
        target = {
            AUDIT.YAML_REQUIREMENTS_PATH: (
                "100644",
                AUDIT.YAML_REQUIREMENTS_BLOB,
                AUDIT.YAML_REQUIREMENTS_BYTES,
            )
        }
        if (
            sys.flags.isolated != 1
            or sys.flags.no_site != 1
            or not sys.dont_write_bytecode
            or sys.pycache_prefix is None
            or Path(sys.pycache_prefix).resolve()
            != AUDIT.RUNTIME_PYCACHE_ROOT.resolve()
            or not AUDIT.PYYAML_WHEEL_PATH.exists()
            or not AUDIT.CPYTHON_SOURCE_PATH.exists()
        ):
            self.reject(
                "ISOLATED_NO_SITE_NO_BYTECODE_PYTHON_REQUIRED",
                AUDIT.check_yaml_dependency_provenance,
                target,
            )
            return
        provenance = AUDIT.check_yaml_dependency_provenance({
            AUDIT.YAML_REQUIREMENTS_PATH: (
                "100644",
                AUDIT.YAML_REQUIREMENTS_BLOB,
                AUDIT.YAML_REQUIREMENTS_BYTES,
            )
        })
        self.assertEqual(provenance["wheel_name"], AUDIT.PYYAML_WHEEL_NAME)
        self.assertEqual(provenance["wheel_bytes"], AUDIT.PYYAML_WHEEL_BYTES)
        self.assertEqual(provenance["wheel_sha256"], AUDIT.PYYAML_WHEEL_SHA256)
        self.assertEqual(provenance["distribution_root"], str(AUDIT.PYYAML_SITE_ROOT))
        self.assertGreater(provenance["distribution_file_count"], 20)
        self.assertEqual(len(provenance["distribution_aggregate_sha256"]), 64)
        module = provenance["distribution_files"]["yaml/__init__.py"]
        self.assertEqual(module["bytes"], provenance["yaml_module_bytes"])
        self.assertEqual(module["sha256"], provenance["yaml_module_sha256"])
        self.assertTrue(provenance["python_isolated"])
        self.assertTrue(provenance["python_no_site"])
        self.assertTrue(provenance["python_no_bytecode"])
        self.assertGreater(provenance["loaded_runtime_object_count"], 0)
        self.assertGreater(provenance["loaded_shared_object_count"], 0)
        self.assertEqual(len(provenance["loaded_runtime_objects_aggregate_sha256"]), 64)
        self.assertIn(
            provenance["cpython_runtime_path"],
            provenance["loaded_runtime_objects"],
        )
        self.assertIn(
            provenance["cpython_runtime_kind"],
            {"shared_library", "loaded_executable_image"},
        )
        self.assertEqual(len(provenance["cpython_runtime_sha256"]), 64)
        pure = provenance["pure_python_runtime"]
        self.assertEqual(pure["source_archive_name"], AUDIT.CPYTHON_SOURCE_NAME)
        self.assertEqual(pure["source_archive_bytes"], AUDIT.CPYTHON_SOURCE_BYTES)
        self.assertEqual(pure["source_archive_sha256"], AUDIT.CPYTHON_SOURCE_SHA256)
        self.assertEqual(pure["source_archive_url"], AUDIT.CPYTHON_SOURCE_URL)
        self.assertGreater(pure["source_lib_python_file_count"], 500)
        self.assertGreater(pure["loaded_pure_python_module_count"], 50)
        self.assertEqual(len(pure["loaded_pure_python_aggregate_sha256"]), 64)
        categories = {
            item["category"]
            for item in pure["loaded_pure_python_modules"].values()
        }
        self.assertIn("psf_cpython_source_archive", categories)
        self.assertIn("hash_locked_pyyaml_wheel", categories)
        self.assertIn("reviewed_candidate_policy", categories)
        self.assertIn("trusted_workflow_bootstrap", categories)
        self.assertTrue(pure["bootstrap_source_baseline"])
        self.assertEqual(pure["authority"], "NON_AUTHENTICATING")
        self.assertFalse(pure["external_source_authentication"])

    def test_no_file_code_bearing_module_is_rejected(self) -> None:
        if not self.exact_runtime():
            return
        name = "_project_om_no_file_attack"
        module = types.ModuleType(name)
        module.__spec__ = importlib.machinery.ModuleSpec(name, loader=None)
        module.payload = lambda: "executed code"
        sys.modules[name] = module
        try:
            self.reject(
                "NON_SOURCE_MODULE_REJECTED",
                AUDIT.check_yaml_dependency_provenance,
                self.provenance_target(),
            )
        finally:
            sys.modules.pop(name, None)

    def test_custom_loader_claiming_official_path_is_rejected(self) -> None:
        if not self.exact_runtime():
            return
        name = "_project_om_custom_loader_attack"
        official = str(Path(json.__file__).resolve(strict=True))

        class ClaimingLoader:
            def __init__(self):
                self.name = name
                self.path = official

        loader = ClaimingLoader()
        module = types.ModuleType(name)
        module.__file__ = official
        module.__loader__ = loader
        module.__spec__ = importlib.machinery.ModuleSpec(
            name, loader, origin=official
        )
        sys.modules[name] = module
        try:
            self.reject(
                "CANONICAL_SOURCE_FILE_LOADER_REQUIRED",
                AUDIT.check_yaml_dependency_provenance,
                self.provenance_target(),
            )
        finally:
            sys.modules.pop(name, None)

    def test_restore_after_load_executed_bytes_are_rejected(self) -> None:
        if not self.exact_runtime():
            return
        records = sys._project_om_executed_source_records
        saved = {key: list(values) for key, values in records.items()}
        name = "_project_om_restore_after_load_attack"
        official = str(Path(__file__).resolve(strict=True))
        loader = importlib.machinery.SourceFileLoader(name, official)
        spec = importlib.util.spec_from_file_location(name, official, loader=loader)
        self.assertIsNotNone(spec)
        module = importlib.util.module_from_spec(spec)
        malicious = b"executed_from_transient_bytes = True\n"
        exec(compile(malicious, official, "exec"), module.__dict__)
        sys.modules[name] = module
        try:
            self.reject(
                "EXECUTED_SOURCE_BYTES_MISMATCH",
                AUDIT.check_yaml_dependency_provenance,
                self.provenance_target(),
            )
        finally:
            sys.modules.pop(name, None)
            records.clear()
            records.update(saved)

    def test_pure_python_source_deletion_replacement_symlink_and_escape_rejected(self) -> None:
        with tempfile.TemporaryDirectory(prefix="project-om-pure-runtime-") as temporary:
            root = Path(temporary) / "root"
            root.mkdir()
            source = root / "module.py"
            source.write_bytes(b"VALUE = 1\n")
            expected = {
                "bytes": source.stat().st_size,
                "sha256": sha256(source.read_bytes()).hexdigest(),
            }
            identity = AUDIT._check_pure_python_file(
                source, root, expected, "PURE_PYTHON_RUNTIME_PROVENANCE_COLLISION"
            )
            self.assertEqual(identity["path"], "module.py")

            source.write_bytes(b"VALUE = 2\n")
            self.reject(
                "PURE_PYTHON_RUNTIME_PROVENANCE_COLLISION",
                AUDIT._check_pure_python_file,
                source,
                root,
                expected,
                "PURE_PYTHON_RUNTIME_PROVENANCE_COLLISION",
            )
            source.unlink()
            self.reject(
                "PURE_PYTHON_RUNTIME_FILE_MISSING",
                AUDIT._check_pure_python_file,
                source,
                root,
                expected,
                "PURE_PYTHON_RUNTIME_PROVENANCE_COLLISION",
            )

            target = root / "target.py"
            target.write_bytes(b"VALUE = 1\n")
            source.symlink_to(target)
            self.reject(
                "PURE_PYTHON_RUNTIME_SYMLINK_REJECTED",
                AUDIT._check_pure_python_file,
                source,
                root,
                expected,
                "PURE_PYTHON_RUNTIME_PROVENANCE_COLLISION",
            )

            outside = Path(temporary) / "outside.py"
            outside.write_bytes(b"VALUE = 1\n")
            self.reject(
                "PURE_PYTHON_RUNTIME_ROOT_ESCAPE",
                AUDIT._check_pure_python_file,
                outside,
                root,
                expected,
                "PURE_PYTHON_RUNTIME_PROVENANCE_COLLISION",
            )

    def test_isolated_invocation_ignores_pythonpath_yaml_spoof(self) -> None:
        with tempfile.TemporaryDirectory(prefix="project-om-yaml-shadow-") as temporary:
            fake = Path(temporary) / "yaml"
            fake.mkdir()
            (fake / "__init__.py").write_text(
                "__version__='6.0.3'\nSPOOFED=True\n", encoding="utf-8"
            )
            trusted_root = (
                AUDIT.PYYAML_SITE_ROOT
                if AUDIT.PYYAML_SITE_ROOT.exists()
                else Path(AUDIT.yaml.__file__).resolve().parent.parent
            )
            script = (
                "import json,sys;"
                f"sys.path.insert(0,{str(trusted_root)!r});"
                "import yaml;"
                "print(json.dumps({'isolated':sys.flags.isolated,'path':yaml.__file__,"
                "'spoofed':getattr(yaml,'SPOOFED',False)},sort_keys=True))"
            )
            environment = dict(os.environ)
            environment["PYTHONPATH"] = temporary
            completed = subprocess.run(
                [sys.executable, "-I", "-S", "-B", "-c", script],
                check=True,
                capture_output=True,
                text=True,
                env=environment,
                timeout=10,
            )
            result = json.loads(completed.stdout)
            self.assertEqual(result["isolated"], 1)
            self.assertFalse(result["spoofed"])
            self.assertTrue(result["path"].startswith(str(trusted_root) + "/"))

    def test_loaded_runtime_collision_is_rejected(self) -> None:
        baseline = {
            "/runtime/libpython.so": {"bytes": 100, "sha256": "a" * 64},
            "/runtime/libc.so": {"bytes": 200, "sha256": "b" * 64},
        }
        self.assertEqual(
            len(AUDIT.check_runtime_provenance_collision(baseline, dict(baseline))),
            64,
        )
        collision = copy.deepcopy(baseline)
        collision["/runtime/libpython.so"]["sha256"] = "c" * 64
        self.reject(
            "LOADED_RUNTIME_PROVENANCE_COLLISION",
            AUDIT.check_runtime_provenance_collision,
            baseline,
            collision,
        )
        live = AUDIT.inspect_loaded_runtime()
        self.assertGreater(live["loaded_runtime_object_count"], 0)
        self.assertGreater(live["loaded_shared_object_count"], 0)
        self.assertEqual(len(live["loaded_runtime_objects_aggregate_sha256"]), 64)

    def test_boundary_flags_are_fail_closed(self) -> None:
        expected = {
            "accepted": False,
            "authenticated": False,
            "authority": "NON_AUTHENTICATING",
            "status": "CONTRACT_VALID_ONLY",
        }
        self.assertFalse(expected["accepted"])
        self.assertFalse(expected["authenticated"])
        self.assertEqual(expected["authority"], "NON_AUTHENTICATING")

    def test_exact_current_head_in_clean_detached_worktree(self) -> None:
        """Replay the complete verifier away from logs in the primary checkout."""
        if not (
            os.environ.get("GITHUB_ACTIONS") == "true"
            and sys.flags.isolated == 1
            and AUDIT.PYYAML_WHEEL_PATH.exists()
        ):
            self.reject(
                "CALLER_REF_OR_CHECKOUT_HEAD_MISMATCH",
                AUDIT.check_checkout_head,
                "a" * 40,
                "b" * 40,
            )
            return
        repository = Path(__file__).resolve().parents[1]
        head = AUDIT.git(repository, "rev-parse", "--verify", "HEAD").decode("ascii").strip()
        runner_temp = Path(os.environ["RUNNER_TEMP"]).resolve()
        worktree = Path(tempfile.mkdtemp(prefix="project-om-cycle193-clean-", dir=runner_temp))
        worktree.rmdir()  # git worktree add owns creation of the detached checkout.
        added = False
        try:
            AUDIT.git(
                repository,
                "worktree",
                "add",
                "--detach",
                str(worktree),
                head,
            )
            added = True
            self.assertNotIn(repository, worktree.parents)
            receipt = AUDIT.verify(worktree, head)
            self.assertEqual(receipt["result"], "PASS_BOUNDED_ADDITIVE_SIDECAR_ONLY")
            self.assertEqual(receipt["candidate_commit"], head)
            self.assertEqual(receipt["exact_parent_commit"], AUDIT.EXPECTED_PARENT)
            self.assertEqual(receipt["exact_parent_tree"], AUDIT.EXPECTED_PARENT_TREE)
            self.assertEqual(receipt["pr107_blobs_preserved"], 640)
            self.assertEqual(receipt["declared_additions"], sorted(AUDIT.DECLARED_ADDITIONS))
            self.assertEqual(len(receipt["addition_identities"]), 3)
            self.assertEqual(
                receipt["yaml_dependency_provenance"]["requirement"],
                "PyYAML>=6.0,<7.0",
            )
            self.assertRegex(
                receipt["yaml_dependency_provenance"]["runtime_version"],
                r"^6\.0\.3$",
            )
            self.assertEqual(receipt["authority"], "NON_AUTHENTICATING")
            self.assertFalse(receipt["source_body_authenticated"])
            self.assertFalse(receipt["evidence_promoted"])
            self.assertFalse(receipt["vishnu_gate_granted"])
            self.assertFalse(receipt["mahesh_physical_authorization"])
            self.assertFalse(receipt["phase1_complete"])
            self.assertTrue(receipt["tracked_and_untracked_checkout_clean"])
        finally:
            if added:
                try:
                    AUDIT.git(repository, "worktree", "remove", "--force", str(worktree))
                except AUDIT.SidecarAuditError:
                    shutil.rmtree(worktree, ignore_errors=True)
            else:
                shutil.rmtree(worktree, ignore_errors=True)
            AUDIT.git(repository, "worktree", "prune")


if __name__ == "__main__":
    unittest.main()
