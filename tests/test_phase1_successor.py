import unittest
from tools.verify_phase1_successor import check

class SuccessorTests(unittest.TestCase):
    def setUp(self):
        self.base = {"old.py": ("100644", "blob", "a"*40)}
        self.target = {**self.base, "new.py": ("100644", "blob", "b"*40)}
        self.allowed = frozenset({"new.py"})
    def test_exact_additions(self):
        self.assertEqual(check(self.base, self.target, self.allowed)["base_files_preserved"], 1)
    def test_old_file_changed(self):
        self.target["old.py"] = ("100644", "blob", "c"*40)
        with self.assertRaises(ValueError): check(self.base, self.target, self.allowed)
    def test_old_file_removed(self):
        del self.target["old.py"]
        with self.assertRaises(ValueError): check(self.base, self.target, self.allowed)
    def test_extra_file(self):
        self.target["extra.py"] = ("100644", "blob", "c"*40)
        with self.assertRaises(ValueError): check(self.base, self.target, self.allowed)
    def test_missing_addition(self):
        with self.assertRaises(ValueError): check(self.base, self.base, self.allowed)
    def test_nonregular_addition(self):
        self.target["new.py"] = ("120000", "blob", "b"*40)
        with self.assertRaises(ValueError): check(self.base, self.target, self.allowed)
    def test_permission_change(self):
        self.target["old.py"] = ("100755", "blob", "a"*40)
        with self.assertRaises(ValueError): check(self.base, self.target, self.allowed)
    def test_no_implicit_extra_helpers(self):
        self.target["tools/anything.py"] = ("100644", "blob", "b"*40)
        with self.assertRaises(ValueError): check(self.base, self.target, self.allowed)
