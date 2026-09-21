"""Repository-authority-bound entry points for the bounded workbench example."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
import unittest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("compile", "improvement-tests"))
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    if args.operation == "compile":
        # Read-only syntax compilation: do not create source-tree bytecode.
        for path in sorted((root / "src").rglob("*.py")):
            compile(path.read_bytes(), str(path.relative_to(root)), "exec")
        return 0
    suite = unittest.defaultTestLoader.discover(
        str(root / "tests"), pattern="test_self_improvement.py"
    )
    return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
