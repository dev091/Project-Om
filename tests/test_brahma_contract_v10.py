"""Cycle143 regressions for pre-Git repository and portable-path validation."""

from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest import mock

from src.brahma import evidence_adapter as adapter
from src.brahma.evidence_adapter import load_evidence_package
from tests import test_brahma_contract_v9 as v9


class BrahmaContractV10Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        v9.BrahmaContractV9Tests.setUpClass()
        cls.base = v9.BrahmaContractV9Tests.base
        cls.target = v9.BrahmaContractV9Tests.target
        cls.authority = v9.BrahmaContractV9Tests.authority

    @classmethod
    def tearDownClass(cls) -> None:
        v9.BrahmaContractV9Tests.tearDownClass()

    @staticmethod
    def _clone(source: Path, destination: Path) -> None:
        subprocess.run(
            ("/usr/bin/git", "clone", "-q", "--no-hardlinks", str(source),
             str(destination)), check=True,
        )
        subprocess.run(
            ("/usr/bin/git", "-C", str(destination), "remote", "set-url",
             "origin", "https://github.com/dev091/Project-Om.git"), check=True,
        )

    def _pair(self, root: Path) -> tuple[Path, Path]:
        target = root / "target"
        authority = root / "authority"
        self._clone(self.target, target)
        # The immutable operations fixture intentionally contains only the
        # object closure needed by the authority contract, not a cloneable full
        # historical tree.  Preserve it byte-for-byte for adversarial probes.
        shutil.copytree(self.authority, authority)
        subprocess.run(
            ("/usr/bin/git", "-C", str(authority), "remote", "set-url",
             "origin", "https://github.com/dev091/Project-Om.git"), check=True,
        )
        return target, authority

    @staticmethod
    def _replace_with_symlink(repository: Path, relative: str, external: Path) -> None:
        component = repository / relative
        component.rename(external)
        component.symlink_to(external, target_is_directory=True)

    def test_all_required_metadata_symlinks_reject_before_any_git_command(self) -> None:
        cases = (
            ("target", ".git/refs"),
            ("authority", ".git/refs"),
            ("target", ".git/objects/info"),
            ("authority", ".git/objects/info"),
            ("target", ".git/objects/pack"),
            ("authority", ".git/objects/pack"),
        )
        for which, relative in cases:
            with self.subTest(which=which, relative=relative), tempfile.TemporaryDirectory(
                    dir=self.base) as temporary:
                root = Path(temporary)
                target, authority = self._pair(root)
                repository = target if which == "target" else authority
                external = root / f"external-{which}-{relative.replace('/', '-')}"
                self._replace_with_symlink(repository, relative, external)
                with mock.patch.object(adapter, "_bounded", wraps=adapter._bounded) as bounded:
                    with self.assertRaises(ValueError):
                        load_evidence_package(
                            target, authority_repository_root=authority
                        )
                self.assertEqual(bounded.call_count, 0)

    def test_loose_object_fanout_symlinks_reject_before_any_git_command(self) -> None:
        for which in ("target", "authority"):
            with self.subTest(which=which), tempfile.TemporaryDirectory(
                    dir=self.base) as temporary:
                root = Path(temporary)
                target, authority = self._pair(root)
                repository = target if which == "target" else authority
                objects = repository / ".git/objects"
                # A packed clone need not contain a loose-object fanout. Create
                # an inert blob in this disposable fixture, not in source/main.
                fixture_blob = subprocess.run(
                    ("/usr/bin/git", "-C", str(repository), "hash-object", "-w", "--stdin"),
                    input=b"Project OM loose-object fanout test fixture\n",
                    stdout=subprocess.PIPE, check=True,
                ).stdout.decode("ascii").strip()
                self.assertTrue((objects / fixture_blob[:2] / fixture_blob[2:]).is_file())
                fanouts = sorted(path for path in objects.iterdir()
                                  if path.is_dir() and len(path.name) == 2)
                self.assertTrue(fanouts)
                external = root / f"external-{which}-fanout"
                self._replace_with_symlink(
                    repository, str(fanouts[0].relative_to(repository)), external
                )
                with mock.patch.object(adapter, "_bounded", wraps=adapter._bounded) as bounded:
                    with self.assertRaises(ValueError):
                        load_evidence_package(
                            target, authority_repository_root=authority
                        )
                self.assertEqual(bounded.call_count, 0)

    def test_invalid_authority_is_prevalidated_before_target_git_command(self) -> None:
        with tempfile.TemporaryDirectory(dir=self.base) as temporary:
            root = Path(temporary)
            target, authority = self._pair(root)
            external = root / "external-authority-git"
            self._replace_with_symlink(authority, ".git", external)
            with mock.patch.object(adapter, "_bounded", wraps=adapter._bounded) as bounded:
                with self.assertRaises(ValueError):
                    load_evidence_package(target, authority_repository_root=authority)
            self.assertEqual(bounded.call_count, 0)

    def test_portable_path_policy_rejects_devices_normalization_and_separators(self) -> None:
        unsafe = (
            "CON", "src/AUX.txt", "src/prn.data", "src/NUL", "COM1",
            "src/lpt9.log", "src/e\u0301vidence", "src/\u2028evidence",
            "src/\u2029evidence", "src/\u202eevidence", "src/\x01evidence",
        )
        for value in unsafe:
            with self.subTest(value=repr(value)), self.assertRaises(ValueError):
                adapter._safe_path(value, "probe")
        self.assertEqual(adapter._safe_path("src/brahma/evidence.json", "probe"),
                         "src/brahma/evidence.json")

    def test_missing_trusted_leaf_and_parent_are_stable_typed_rejections(self) -> None:
        for relative in ("src/brahma/safe_water.py", "src/brahma"):
            with self.subTest(relative=relative), tempfile.TemporaryDirectory(
                    dir=self.base) as temporary:
                target, authority = self._pair(Path(temporary))
                missing = target / relative
                if missing.is_dir():
                    shutil.rmtree(missing)
                else:
                    missing.unlink()
                with self.assertRaises(ValueError) as raised:
                    load_evidence_package(target, authority_repository_root=authority)
                self.assertNotIsInstance(raised.exception.__cause__, TypeError)


if __name__ == "__main__":
    unittest.main(verbosity=2)
