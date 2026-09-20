import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class ControllerCacheIsolationTests(unittest.TestCase):
    def test_controller_python_imports_use_external_cache_and_keep_checkout_clean(self):
        root = Path(__file__).resolve().parents[1]
        workflow = root / ".github/workflows/cycle254-controller-cache-isolation.yml"
        text = workflow.read_text()
        marker = "PYTHONPYCACHEPREFIX: /tmp/cycle254-controller-pycache"
        self.assertIn(marker, text)
        self.assertLess(text.index(marker), text.index("python -m pip"))
        self.assertIn('mkdir -p "$EVIDENCE" "$PROJECT_OM_RAW_TASK_CACHE_EVIDENCE" "$PYTHONPYCACHEPREFIX"', text)
        before = subprocess.check_output(
            ["git", "status", "--porcelain=v1", "-z", "--untracked-files=all"], cwd=root
        )
        self.assertEqual(before, b"")
        with tempfile.TemporaryDirectory(prefix="cycle254-controller-pycache-") as temporary:
            cache = Path(temporary) / "pycache"
            env = dict(os.environ)
            env["PYTHONPYCACHEPREFIX"] = str(cache)
            completed = subprocess.run(
                [sys.executable, "-c",
                 "from src.council.workbench import _load_operations_source_authority"],
                cwd=root, env=env, text=True, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
            )
            self.assertEqual(completed.returncode, 0, completed.stdout)
            self.assertTrue(any(cache.rglob("*.pyc")))
        after = subprocess.check_output(
            ["git", "status", "--porcelain=v1", "-z", "--untracked-files=all"], cwd=root
        )
        self.assertEqual(after, before)
        self.assertFalse((root / "src/council/__pycache__").exists())


if __name__ == "__main__":
    unittest.main()
