#!/usr/bin/env python3
"""Every guard in a module, disabled one at a time.

Usage:

    python3 scripts/mutate_guards.py src/brahma/resources.py /tmp/mut
    python3 scripts/mutate_guards.py --run /tmp/mut src/brahma/resources.py

A guard is an `if` whose body raises. Replacing its condition with `False`
is a real semantic change -- the rule stops being enforced -- and is not the
no-op of deleting the `if` while leaving the body, which still raises
unconditionally and is a different program rather than an unguarded one.

A mutation table nobody can regenerate is a claim without a method, so the
generator lives here rather than in a scratch directory. It covers exactly
one mutation operator -- guard removal -- and says so: a 42/42 result is
evidence about deletable guards, not about every defect a suite might miss.
"""
from __future__ import annotations

import ast
import json
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _raises(node: ast.AST) -> bool:
    return any(isinstance(n, ast.Raise) for n in ast.walk(node))


def _is_main_guard(test: ast.AST) -> bool:
    """`if __name__ == "__main__":` is not a guard.

    Its body is `raise SystemExit(main())`, which matched the raises test and
    produced two unkillable "survivors" -- a module entry point cannot be
    pinned by a unit test, and counting it inflates both the denominator and
    the survivor list. A tool that reports work nobody can do is worse than
    one that reports less.
    """
    return (
        isinstance(test, ast.Compare)
        and isinstance(test.left, ast.Name)
        and test.left.id == "__name__"
    )


def generate(target: pathlib.Path, out_dir: pathlib.Path) -> int:
    """Write one mutant per guard, plus an index describing them."""
    src = target.read_text(encoding="utf-8")
    tree = ast.parse(src)
    lines = src.splitlines(keepends=True)

    guards = []
    for node in ast.walk(tree):
        if isinstance(node, ast.If) and any(_raises(s) for s in node.body):
            test = node.test
            if isinstance(test, ast.Constant):  # already `if False:`
                continue
            if _is_main_guard(test):
                continue
            guards.append(
                (test.lineno, test.col_offset, test.end_lineno, test.end_col_offset)
            )

    out_dir.mkdir(parents=True, exist_ok=True)
    # Clear stale mutants: a shorter module would otherwise leave a previous
    # run's files behind, and a reader of the directory would miscount.
    for stale in out_dir.glob("m*.py"):
        stale.unlink()

    index = []
    for i, (lineno, col, end_lineno, end_col) in enumerate(guards):
        new = list(lines)
        if lineno == end_lineno:
            line = new[lineno - 1]
            new[lineno - 1] = line[:col] + "False" + line[end_col:]
        else:
            new[lineno - 1] = new[lineno - 1][:col] + "False" + new[end_lineno - 1][end_col:]
            for j in range(lineno, end_lineno):
                new[j] = ""
        (out_dir / f"m{i:03d}.py").write_text("".join(new), encoding="utf-8")
        snippet = " ".join("".join(lines[lineno - 1:end_lineno]).split())[:70]
        index.append({"id": f"m{i:03d}", "line": lineno, "guard": snippet})

    (out_dir / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    print(f"{len(index)} guards found in {target}")
    return 0


def run(out_dir: pathlib.Path, target: pathlib.Path) -> int:
    """Apply each mutant in turn and report which the suite fails to catch."""
    index = json.loads((out_dir / "index.json").read_text(encoding="utf-8"))
    original = target.read_text(encoding="utf-8")
    env = {"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1"}
    if os.name == "nt":
        # Windows cannot start Python without SYSTEMROOT. PATH stays limited
        # to the system directory, for the same reason it is minimal above:
        # a mutant's verdict must not depend on what else is installed.
        system_root = os.environ.get("SYSTEMROOT", r"C:\Windows")
        env = {
            "PATH": rf"{system_root}\System32;{system_root}",
            "SYSTEMROOT": system_root,
            "PYTHONDONTWRITEBYTECODE": "1",
        }
    killed, survived = [], []
    try:
        for entry in index:
            target.write_text(
                (out_dir / f"{entry['id']}.py").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, "-m", "unittest", "discover", "tests", "-q"],
                cwd=ROOT, capture_output=True, text=True, env=env, timeout=900,
            )
            (survived if result.returncode == 0 else killed).append(entry)
    finally:
        target.write_text(original, encoding="utf-8")

    print(f"{len(killed)}/{len(index)} killed")
    for entry in survived:
        print(f"  SURVIVED line {entry['line']:>4}  {entry['guard']}")
    (out_dir / "result.json").write_text(
        json.dumps({"target": str(target), "killed": killed, "survived": survived},
                   indent=1),
        encoding="utf-8",
    )
    print(
        "\nA clean sweep is not a zero survival rate. Bound it:\n"
        f"  python3 skills/fidelity-calibration/calibrate.py "
        f"--observed {len(survived)}/{len(index)}"
    )
    return 1 if survived else 0


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        print(__doc__)
        return 2
    if argv[0] == "--run":
        if len(argv) != 3:
            print("usage: mutate_guards.py --run <mutant-dir> <module>")
            return 2
        return run(pathlib.Path(argv[1]), ROOT / argv[2])
    if len(argv) != 2:
        print("usage: mutate_guards.py <module> <mutant-dir>")
        return 2
    return generate(ROOT / argv[0], pathlib.Path(argv[1]))


if __name__ == "__main__":
    raise SystemExit(main())
