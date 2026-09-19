"""Regression checks for additive integration verification, not science acceptance."""
import copy
import unittest
from tools.verify_source_mapping_integration import check_layout

class IntegrationLayoutTests(unittest.TestCase):
    def setUp(self):
        self.base = {'src/kept.py': ('100644', 'blob', 'a'*40)}
        self.entry = {'path':'src/added.py','mode':'100644','git_blob_sha1':'b'*40}
        self.source = {'src/added.py':('100644','blob','b'*40)}
        self.candidate = {**self.base, **self.source}
    def check(self, base=None, source=None, candidate=None, entries=None):
        return check_layout(self.base if base is None else base,
                            self.source if source is None else source,
                            self.candidate if candidate is None else candidate,
                            [self.entry] if entries is None else entries, set())
    def test_valid_addition(self):
        self.assertEqual(self.check(), [])
    def test_missing_is_explicit(self):
        self.assertEqual(self.check(candidate=self.base), ['src/added.py'])
    def test_baseline_deletion(self):
        with self.assertRaisesRegex(ValueError,'BASELINE_CHANGED'):
            self.check(candidate=self.source)
    def test_baseline_modification(self):
        with self.assertRaisesRegex(ValueError,'BASELINE_CHANGED'):
            self.check(candidate={**self.candidate,'src/kept.py':('100644','blob','c'*40)})
    def test_duplicate_selection(self):
        with self.assertRaisesRegex(ValueError,'DUPLICATE'):
            self.check(entries=[self.entry,copy.deepcopy(self.entry)])
    def test_source_mismatch(self):
        with self.assertRaisesRegex(ValueError,'SOURCE_IDENTITY'):
            self.check(source={})
    def test_mode_change(self):
        with self.assertRaisesRegex(ValueError,'SELECTED_IDENTITY'):
            self.check(candidate={**self.candidate,'src/added.py':('100755','blob','b'*40)})
    def test_extra_file(self):
        with self.assertRaisesRegex(ValueError,'UNREVIEWED_EXTRA'):
            self.check(candidate={**self.candidate,'unreviewed.txt':('100644','blob','f'*40)})
    def test_collision(self):
        entry={**self.entry,'path':'src/kept.py'}
        with self.assertRaisesRegex(ValueError,'SELECTION_COLLISION'):
            self.check(entries=[entry])
    def test_parent_file_collision(self):
        entry={**self.entry,'path':'src/kept.py/child'}
        with self.assertRaisesRegex(ValueError,'SELECTION_COLLISION'):
            self.check(entries=[entry])
    def test_traversal(self):
        with self.assertRaisesRegex(ValueError,'INVALID_SELECTED_PATH'):
            self.check(entries=[{**self.entry,'path':'../outside'}])

if __name__ == '__main__':
    unittest.main()
