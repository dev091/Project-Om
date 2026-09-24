"""Every guard in a module, disabled one at a time.

Usage:

    python3 scripts/mutate_guards.py src/brahma/resources.py /tmp/mut
    python3 scripts/mutate_guards.py --run /tmp/mut src/brahma/resources.py

A mutation table nobody can regenerate is a claim without a method, so the
generator lives here rather than in a scratch directory. It covers exactly
one mutation operator -- guard removal -- and says so: a 42/42 result is
evidence about deletable guards, not about every defect a suite might miss.


A guard is an `if` whose body raises. Replacing its condition with `False`
is a real semantic change -- the rule stops being enforced -- and is not the
no-op of deleting the `if` while leaving the body.
"""
import ast, pathlib, sys

if sys.argv[1] == "--run":
    raise SystemExit(run(sys.argv[2], sys.argv[3]))

target = pathlib.Path(sys.argv[1])
src = target.read_text()
tree = ast.parse(src)
lines = src.splitlines(keepends=True)

def raises(node):
    return any(isinstance(n, ast.Raise) for n in ast.walk(node))

guards = []
for node in ast.walk(tree):
    if isinstance(node, ast.If) and any(raises(s) for s in node.body):
        t = node.test
        if isinstance(t, ast.Constant):      # already `if False:` etc
            continue
        guards.append((t.lineno, t.col_offset, t.end_lineno, t.end_col_offset))

out = []
for lineno, col, end_lineno, end_col in guards:
    new = list(lines)
    if lineno == end_lineno:
        line = new[lineno - 1]
        new[lineno - 1] = line[:col] + "False" + line[end_col:]
    else:
        first = new[lineno - 1]
        last = new[end_lineno - 1]
        new[lineno - 1] = first[:col] + "False" + last[end_col:]
        for i in range(lineno, end_lineno):
            new[i] = ""
    snippet = "".join(lines[lineno - 1:end_lineno]).strip().replace("\n", " ")
    snippet = " ".join(snippet.split())[:70]
    out.append((lineno, snippet, "".join(new)))

import json, os
d = pathlib.Path(sys.argv[2]); d.mkdir(parents=True, exist_ok=True)
index = []
for i, (lineno, snippet, content) in enumerate(out):
    (d / f"m{i:03d}.py").write_text(content)
    index.append({"id": f"m{i:03d}", "line": lineno, "guard": snippet})
(d / "index.json").write_text(json.dumps(index, indent=1))
print(f"{len(out)} guards found in {target}")


def run(directory, target):
    """Apply each mutant in turn and report which the suite fails to catch."""
    import json, subprocess

    root = pathlib.Path(__file__).resolve().parent.parent
    module = root / target
    d = pathlib.Path(directory)
    index = json.loads((d / "index.json").read_text())
    original = module.read_text()
    env = {"PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1"}
    killed, survived = [], []
    try:
        for entry in index:
            module.write_text((d / f"{entry['id']}.py").read_text())
            result = subprocess.run(
                [sys.executable, "-m", "unittest", "discover", "tests", "-q"],
                cwd=root, capture_output=True, text=True, env=env, timeout=600,
            )
            (survived if result.returncode == 0 else killed).append(entry)
    finally:
        module.write_text(original)
    print(f"{len(killed)}/{len(index)} killed")
    for entry in survived:
        print(f"  SURVIVED line {entry['line']:>4}  {entry['guard']}")
    print(
        "\nA clean sweep is not a zero survival rate. Bound it:\n"
        f"  python3 skills/fidelity-calibration/calibrate.py --observed "
        f"{len(survived)}/{len(index)}"
    )
    return 1 if survived else 0
