from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
from unittest import mock

from src.brahma import evidence_adapter as adapter
from src.brahma.evidence_adapter import load_evidence_package

SOURCE_TARGET = Path("/workspace/scratch/54c3adaf339c/cycle142_safety_workspace/target")
SOURCE_AUTHORITY = Path("/workspace/scratch/54c3adaf339c/cycle142_safety_workspace/authority")


def clone_pair(base: Path) -> tuple[Path, Path]:
    target = base / "target"
    authority = base / "authority"
    subprocess.run(("/usr/bin/git", "clone", "-q", "--no-hardlinks",
                    str(SOURCE_TARGET), str(target)), check=True)
    subprocess.run(("/usr/bin/git", "-C", str(target), "remote", "set-url",
                    "origin", "https://github.com/dev091/Project-Om.git"), check=True)
    shutil.copytree(SOURCE_AUTHORITY, authority)
    subprocess.run(("/usr/bin/git", "-C", str(authority), "remote", "set-url",
                    "origin", "https://github.com/dev091/Project-Om.git"), check=True)
    return target, authority


def observe(case_id: str, invalid: bool, fn) -> dict[str, object]:
    bounded_calls = 0
    original = adapter._bounded

    def counted(*args, **kwargs):
        nonlocal bounded_calls
        bounded_calls += 1
        return original(*args, **kwargs)

    try:
        with mock.patch.object(adapter, "_bounded", side_effect=counted):
            value = fn()
        status = "UNSAFE_ACCEPT" if invalid else "ACCEPT"
        error = None
        returned = type(value).__name__
    except Exception as exc:
        status = "REJECT" if invalid else "FALSE_REJECT"
        error = {"type": type(exc).__name__, "message": str(exc)}
        returned = None
    return {"case_id": case_id, "invalid": invalid, "status": status,
            "error": error, "returned_type": returned,
            "bounded_git_calls": bounded_calls}


def load(target: Path, authority: Path):
    return load_evidence_package(target, authority_repository_root=authority)


def component_symlink(which: str, relative: str):
    with tempfile.TemporaryDirectory(prefix="c142-safety-component-") as temporary:
        base = Path(temporary)
        target, authority = clone_pair(base)
        repository = target if which == "target" else authority
        component = repository / relative
        external = base / ("external-" + which + "-" + relative.replace("/", "-"))
        component.rename(external)
        component.symlink_to(external, target_is_directory=True)
        return load(target, authority)


def root_symlink(which: str):
    with tempfile.TemporaryDirectory(prefix="c142-safety-root-") as temporary:
        base = Path(temporary)
        target, authority = clone_pair(base)
        repository = target if which == "target" else authority
        link = base / ("linked-" + which)
        link.symlink_to(repository, target_is_directory=True)
        return load(link if which == "target" else target,
                    link if which == "authority" else authority)


def hostile_environment():
    with tempfile.TemporaryDirectory(prefix="c142-safety-env-") as temporary:
        target, authority = clone_pair(Path(temporary))
        hostile = {
            "GIT_DIR": str(authority / ".git"),
            "GIT_WORK_TREE": "/",
            "GIT_OBJECT_DIRECTORY": "/tmp/hostile-objects",
            "GIT_ALTERNATE_OBJECT_DIRECTORIES": "/tmp/hostile-alternates",
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": "core.repositoryformatversion",
            "GIT_CONFIG_VALUE_0": "99",
            "GIT_SHALLOW_FILE": "/tmp/hostile-shallow",
        }
        with mock.patch.dict(os.environ, hostile):
            return load(target, authority)


cases = [
    observe("positive-exact-pair", False,
            lambda: load(SOURCE_TARGET, SOURCE_AUTHORITY)),
    observe("control-hostile-env-neutralized", False, hostile_environment),
    observe("target-root-symlink", True, lambda: root_symlink("target")),
    observe("authority-root-symlink", True, lambda: root_symlink("authority")),
    observe("target-git-symlink", True,
            lambda: component_symlink("target", ".git")),
    observe("authority-git-symlink", True,
            lambda: component_symlink("authority", ".git")),
    observe("target-objects-symlink", True,
            lambda: component_symlink("target", ".git/objects")),
    observe("authority-objects-symlink", True,
            lambda: component_symlink("authority", ".git/objects")),
    observe("target-refs-symlink", True,
            lambda: component_symlink("target", ".git/refs")),
    observe("authority-refs-symlink", True,
            lambda: component_symlink("authority", ".git/refs")),
    observe("target-head-object-prefix-symlink", True,
            lambda: component_symlink("target", ".git/objects/7e")),
    observe("authority-head-object-prefix-symlink", True,
            lambda: component_symlink("authority", ".git/objects/86")),
]

unsafe_paths = {
    "path-cf-rlo": "src/\u202ebrahma/file",
    "path-control": "src/\u0001/file",
    "path-traversal": "../src/brahma",
    "path-backslash": "src\\brahma",
    "path-colon": "src:brahma",
    "path-trailing-dot": "src/brahma.",
    "path-windows-con": "CON",
    "path-windows-aux-ext": "src/AUX.txt",
    "path-nfd": "src/e\u0301vidence",
    "path-line-separator": "src/\u2028evidence",
}
for case_id, value in unsafe_paths.items():
    cases.append(observe(case_id, True, lambda value=value: adapter._safe_path(value, "probe")))

invalid = [case for case in cases if case["invalid"]]
controls = [case for case in cases if not case["invalid"]]
result = {
    "schema_version": "project-om.cycle142.brahma-contract-v9-safety-fresh.v1",
    "cases": cases,
    "invalid_total": len(invalid),
    "invalid_rejected": sum(case["status"] == "REJECT" for case in invalid),
    "unsafe_accepts": sum(case["status"] == "UNSAFE_ACCEPT" for case in invalid),
    "controls_total": len(controls),
    "controls_accepted": sum(case["status"] == "ACCEPT" for case in controls),
    "false_rejects": sum(case["status"] == "FALSE_REJECT" for case in controls),
}
rendered = json.dumps(result, sort_keys=True, indent=2) + "\n"
if os.environ.get("MATRIX_OUT"):
    Path(os.environ["MATRIX_OUT"]).write_text(rendered)
print(rendered, end="")
