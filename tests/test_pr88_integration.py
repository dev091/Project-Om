"""Local synthetic regression tests for the read-only PR88 integration audit."""
import copy
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('closure', Path(__file__).parents[1] / 'tools/verify_pr88_integration.py')
a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a)


class IntegrationAuditTests(unittest.TestCase):
    def setUp(self):
        self.base = {'src/brahma/core.py': ('100644', '1' * 40)}
        self.row = {'path': 'src/council/source_mapping.py', 'mode': '100644',
                    'bytes': 1, 'git_blob_sha1': a.blob_digest(b'x'), 'sha256': sha256(b'x').hexdigest()}
        self.doc = {'entries': [self.row]}
        self.source = {self.row['path']: ('100644', self.row['git_blob_sha1'])}
        self.target = {**self.base, **self.source}
        self.selected = a.selected_entries(self.doc, 1)

    def reject(self, text, fn, *args):
        with self.assertRaisesRegex(a.IntegrationError, text):
            fn(*args)

    def check(self):
        return a.check_trees(self.base, self.source, self.target, self.selected)

    def test_exact_selection_passes(self):
        self.assertEqual(self.check()['selected_additions'], 1)

    def test_modified_base_rejected(self):
        self.target['src/brahma/core.py'] = ('100644', '2' * 40)
        self.reject('BASE_FILE_CHANGED', self.check)

    def test_deleted_base_rejected(self):
        del self.target['src/brahma/core.py']
        self.reject('BASE_FILE_CHANGED', self.check)

    def test_mode_drift_rejected(self):
        self.target['src/brahma/core.py'] = ('100755', '1' * 40)
        self.reject('BASE_FILE_CHANGED', self.check)

    def test_missing_selection_rejected(self):
        del self.target[self.row['path']]
        self.reject('SELECTED_PATH_MISSING', self.check)

    def test_unexpected_addition_rejected(self):
        self.target['src/extra.py'] = ('100644', '2' * 40)
        self.reject('UNEXPECTED_ADDITION', self.check)

    def test_donor_mismatch_rejected(self):
        self.source[self.row['path']] = ('100644', '2' * 40)
        self.reject('DONOR_IDENTITY_MISMATCH', self.check)

    def test_target_mismatch_rejected(self):
        self.target[self.row['path']] = ('100644', '2' * 40)
        self.reject('TARGET_IDENTITY_MISMATCH', self.check)

    def test_collision_rejected(self):
        self.base.update(self.source)
        self.reject('SELECTED_PATH_COLLIDES', self.check)

    def test_only_declared_helpers_permitted(self):
        self.target['tools/audit.py'] = ('100644', '2' * 40)
        r = a.check_trees(self.base, self.source, self.target, self.selected,
                          frozenset({'tools/audit.py'}))
        self.assertEqual(r['additional_audit_files'], ['tools/audit.py'])
        self.target['tools/undeclared.py'] = ('100644', '3' * 40)
        self.reject('UNEXPECTED_ADDITION', a.check_trees, self.base, self.source,
                    self.target, self.selected, frozenset({'tools/audit.py'}))

    def test_duplicate_selection_rejected(self):
        self.doc['entries'].append(copy.deepcopy(self.row))
        self.reject('DUPLICATE_SELECTION', a.selected_entries, self.doc, 2)

    def test_count_rejected(self):
        self.reject('SELECTION_COUNT', a.selected_entries, self.doc, 108)

    def test_unknown_schema_field_rejected(self):
        self.row['extra'] = 'x'
        self.reject('SELECTION_SCHEMA', a.selected_entries, self.doc, 1)

    def test_bool_byte_count_rejected(self):
        self.row['bytes'] = True
        self.reject('INVALID_SELECTION_METADATA', a.selected_entries, self.doc, 1)

    def test_invalid_hash_rejected(self):
        self.row['sha256'] = 'wrong'
        self.reject('INVALID_SELECTION_METADATA', a.selected_entries, self.doc, 1)

    def test_zero_byte_log_allowed(self):
        self.row.update(bytes=0, git_blob_sha1=a.blob_digest(b''), sha256=sha256(b'').hexdigest())
        self.assertEqual(a.selected_entries(self.doc, 1)[self.row['path']]['bytes'], 0)

    def test_invalid_paths_rejected(self):
        for p in ('../x', '/x', 'a//x', 'a/./x', 'a\\x', 'a\nx', 'a\x00x'):
            with self.subTest(path=repr(p)):
                self.reject('INVALID_REPOSITORY_PATH', a.require_path, p)

    def test_moving_ref_rejected(self):
        self.reject('IMMUTABLE_GIT_ID', a.require_sha, 'main')

    def test_strict_json_rejects_duplicate_and_suffix(self):
        self.reject('DUPLICATE_JSON_KEY', a.strict_json, b'{"a":1,"a":2}')
        for raw in (b'{}{}', b'{}\\n', b'\xff'):
            self.reject('INVALID_JSON', a.strict_json, raw)

    def test_float_and_nonfinite_rejected(self):
        for raw in (b'{"x":1.5}', b'{"x":NaN}', b'{"x":1e999}'):
            self.reject('NON_INTEGER_JSON_NUMBER', a.strict_json, raw)

    def test_summary_does_not_mutate_inputs(self):
        before = copy.deepcopy((self.base, self.source, self.target, self.selected))
        self.check()
        self.assertEqual(before, (self.base, self.source, self.target, self.selected))

    def test_parallel_auditors_share_exact_support_allowlist(self):
        from tools.verify_source_mapping_integration import SUPPORT
        self.assertEqual(a.HELPER_PATHS, SUPPORT)
        self.assertEqual(len(SUPPORT), 8)

    def test_reconciled_support_still_rejects_unlisted_file(self):
        from tools.verify_source_mapping_integration import check_layout, SUPPORT
        base = {p: (m, 'blob', h) for p, (m, h) in self.base.items()}
        source = {p: (m, 'blob', h) for p, (m, h) in self.source.items()}
        target = {p: (m, 'blob', h) for p, (m, h) in self.target.items()}
        target.update({p: ('100644', 'blob', '2' * 40) for p in SUPPORT})
        self.assertEqual(check_layout(base, source, target, [self.row]), [])
        target['unreviewed.py'] = ('100644', 'blob', '3' * 40)
        with self.assertRaisesRegex(ValueError, 'UNREVIEWED_EXTRA_PATHS'):
            check_layout(base, source, target, [self.row])

    def test_actual_git_blob_and_tree_not_worktree(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            def git(*args, **kw):
                return subprocess.check_output(['git', '-C', d, *args], stderr=subprocess.DEVNULL, **kw).decode().strip()
            git('init', '-q')
            (root / 'a.txt').write_bytes(b'data\n')
            git('add', 'a.txt')
            git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'fixture')
            commit = git('rev-parse', 'HEAD')
            entries = a.tree(root, commit)
            self.assertEqual(a.read_blob(root, entries['a.txt'][1]), b'data\n')
            (root / 'a.txt').write_text('changed')
            self.assertEqual(a.read_blob(root, entries['a.txt'][1]), b'data\n')
            self.reject('COMMIT_REQUIRED', a.tree, root, entries['a.txt'][1])
            self.reject('BLOB_REQUIRED', a.read_blob, root, commit)


if __name__ == '__main__':
    unittest.main()
