"""Repository-authority-bound entry points for the bounded workbench example."""
from __future__ import annotations

import argparse
import compileall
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
        return 0 if compileall.compile_dir(root / "src", quiet=1) else 1
    suite = unittest.defaultTestLoader.discover(
        str(root / "tests"), pattern="test_self_improvement.py"
    )
    return 0 if unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
