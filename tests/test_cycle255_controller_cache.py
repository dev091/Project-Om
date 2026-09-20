"""Controller cache isolation derived from the exact manifest-bound workflow."""
from hashlib import sha256
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class ControllerCacheIsolationTests(unittest.TestCase):
    def test_controller_python_imports_use_external_cache_and_keep_checkout_clean(self):
        root = Path(__file__).resolve().parents[1]
        manifest = json.loads((root / "research/operations/evaluation-authority.json").read_text())
        identity = manifest["execution_workflow"]
        self.assertEqual(set(identity), {"path", "git_blob_sha", "sha256", "size_bytes"})
        workflow = root / identity["path"]
        data = workflow.read_bytes()
        committed = subprocess.check_output(["git", "show", f"HEAD:{identity['path']}"], cwd=root)
        blob = subprocess.check_output(["git", "rev-parse", f"HEAD:{identity['path']}"], cwd=root, text=True).strip()
        self.assertEqual(data, committed)
        self.assertEqual(blob, identity["git_blob_sha"])
        self.assertEqual(sha256(data).hexdigest(), identity["sha256"])
        self.assertEqual(len(data), identity["size_bytes"])
        text = data.decode()
        matches = re.findall(r"^      PYTHONPYCACHEPREFIX: (.+)$", text, re.MULTILINE)
        self.assertEqual(len(matches), 1)
        cache_contract = matches[0].strip()
        self.assertTrue(cache_contract.startswith("/tmp/project-om-controller-pycache-"))
        self.assertIn("${{ github.event.pull_request.head.sha }}", cache_contract)
        marker = "      PYTHONPYCACHEPREFIX: " + cache_contract
        self.assertLess(text.index(marker), text.index("python -m pip"))
        self.assertIn('mkdir -p "$EVIDENCE" "$PROJECT_OM_RAW_TASK_CACHE_EVIDENCE" "$EVIDENCE/candidate-task-cache" "$PYTHONPYCACHEPREFIX"', text)
        before = subprocess.check_output(["git", "status", "--porcelain=v1", "-z", "--untracked-files=all"], cwd=root)
        self.assertEqual(before, b"")
        with tempfile.TemporaryDirectory(prefix="project-om-controller-pycache-") as temporary:
            cache = Path(temporary) / "pycache"
            env = dict(os.environ); env["PYTHONPYCACHEPREFIX"] = str(cache)
            completed = subprocess.run([sys.executable, "-c", "from src.council.workbench import _load_operations_source_authority"], cwd=root, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            self.assertEqual(completed.returncode, 0, completed.stdout)
            self.assertTrue(any(cache.rglob("*.pyc")))
        after = subprocess.check_output(["git", "status", "--porcelain=v1", "-z", "--untracked-files=all"], cwd=root)
        self.assertEqual(after, before)
        self.assertFalse((root / "src/council/__pycache__").exists())


if __name__ == "__main__":
    unittest.main()
