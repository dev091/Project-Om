"""Explicit successor delta tests; no changes to historical donor auditors."""
from copy import deepcopy
import unittest
from tools.verify_phase1_candidate import check_delta

class Phase1DeltaTests(unittest.TestCase):
    def setUp(self):
        self.base={p:('100644','blob','a'*40) for p in ('keep','change')}
        self.current={**self.base,'change':('100644','blob','b'*40),'add':('100644','blob','c'*40)}
    def check(self, b=None, c=None):
        return check_delta(self.base if b is None else b,self.current if c is None else c,
                           frozenset({'change'}),frozenset({'add'}))
    def test_exact_change_passes(self): self.assertEqual(1,self.check()['preserved_files'])
    def test_deleted_base_rejects(self):
        del self.current['keep']
        with self.assertRaisesRegex(ValueError,'DELETED'): self.check()
    def test_unlisted_modification_rejects(self):
        self.current['keep']=('100644','blob','b'*40)
        with self.assertRaisesRegex(ValueError,'MODIFIED'): self.check()
    def test_missing_intended_change_rejects(self):
        self.current['change']=self.base['change']
        with self.assertRaisesRegex(ValueError,'MODIFIED'): self.check()
    def test_extra_addition_rejects(self):
        self.current['surprise']=('100644','blob','d'*40)
        with self.assertRaisesRegex(ValueError,'ADDITION'): self.check()
    def test_missing_addition_rejects(self):
        del self.current['add']
        with self.assertRaisesRegex(ValueError,'ADDITION'): self.check()
    def test_nonregular_added_object_rejects(self):
        self.current['add']=('120000','blob','c'*40)
        with self.assertRaisesRegex(ValueError,'REGULAR'): self.check()
    def test_malformed_git_identity_rejects(self):
        self.current['add']=('100644','blob','invalid')
        with self.assertRaisesRegex(ValueError,'REGULAR'): self.check()
    def test_declaration_collision_rejects(self):
        self.base['add']=('100644','blob','c'*40)
        with self.assertRaisesRegex(ValueError,'DECLARATION'): self.check()
    def test_diagnostic_does_not_mutate_input(self):
        b,c=deepcopy(self.base),deepcopy(self.current);self.check()
        self.assertEqual(b,self.base);self.assertEqual(c,self.current)

if __name__=='__main__': unittest.main()
