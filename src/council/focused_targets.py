"""Repository-bound agreement verifier for explicit focused unittest targets."""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from typing import Any
import importlib.util
import json
import re
import subprocess
import unittest
import unicodedata


_BEGIN = "# FOCUSED_TARGETS_BEGIN"
_END = "# FOCUSED_TARGETS_END"
_TARGET = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*){2,}")
_HEX40 = re.compile(r"[0-9a-f]{40}")


def _git(root: Path, *args: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(root), *args], check=True, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ).stdout


def _canonical_path(value: str) -> bool:
    return (
        isinstance(value, str)
        and value
        and "\\" not in value
        and not Path(value).is_absolute()
        and str(Path(value)) == value
        and ".." not in Path(value).parts
        and all(unicodedata.category(ch) not in {"Cc", "Cf", "Cs"} for ch in value)
    )


def extract_focused_targets(workflow_bytes: bytes) -> tuple[str, ...]:
    """Extract the one closed explicit-target block; discovery fallback is forbidden."""
    text = workflow_bytes.decode("utf-8")
    if text.count(_BEGIN) != 1 or text.count(_END) != 1:
        raise ValueError("workflow must contain one focused-target boundary")
    block = text.split(_BEGIN, 1)[1].split(_END, 1)[0]
    targets = []
    for raw in block.splitlines():
        value = raw.strip()
        if not value or value in {"cases=(", ")"}:
            continue
        if any(token in value for token in ("discover", "*", "$(", "${", "--pattern")):
            raise ValueError("focused targets must be closed explicit identities")
        if not _TARGET.fullmatch(value):
            raise ValueError("malformed focused unittest target")
        targets.append(value)
    if not targets or len(set(targets)) != len(targets):
        raise ValueError("focused targets must be nonempty and unique")
    return tuple(targets)


def _resolve_target(root: Path, target: str) -> tuple[str, str, tuple[str, ...]]:
    parts = target.split(".")
    matches = []
    for index in range(2, len(parts)):
        path = "/".join(parts[:index]) + ".py"
        if _canonical_path(path) and (root / path).is_file():
            matches.append((index, path))
    if len(matches) != 1:
        raise ValueError("focused target has absent or ambiguous repository module")
    index, path = matches[0]
    attributes = tuple(parts[index:])
    if not attributes:
        raise ValueError("focused target must name a TestCase class")
    return ".".join(parts[:index]), path, attributes


def verify_focused_targets(root: str | Path) -> dict[str, Any]:
    """Bind workflow targets to HEAD path/blob/bytes and import-resolve each identity."""
    root = Path(root).resolve(strict=True)
    manifest_path = "research/operations/evaluation-authority.json"
    manifest_bytes = _git(root, "show", f"HEAD:{manifest_path}")
    if (root / manifest_path).read_bytes() != manifest_bytes:
        raise ValueError("worktree manifest differs from HEAD")
    manifest = json.loads(manifest_bytes)
    workflow = manifest.get("execution_workflow")
    if not isinstance(workflow, dict) or set(workflow) != {
        "path", "git_blob_sha", "sha256", "size_bytes"
    }:
        raise ValueError("manifest workflow identity is incomplete")
    path = workflow["path"]
    if (
        not _canonical_path(path)
        or Path(path).parent != Path(".github/workflows")
        or Path(path).suffix not in {".yml", ".yaml"}
    ):
        raise ValueError("manifest workflow path is noncanonical")
    data = _git(root, "show", f"HEAD:{path}")
    blob = _git(root, "rev-parse", f"HEAD:{path}").decode().strip()
    if (
        not _HEX40.fullmatch(blob)
        or (root / path).read_bytes() != data
        or workflow != {
            "path": path,
            "git_blob_sha": blob,
            "sha256": sha256(data).hexdigest(),
            "size_bytes": len(data),
        }
    ):
        raise ValueError("manifest workflow path/blob/bytes mismatch")
    file_rows = {
        item.get("path"): item for item in manifest.get("files", [])
        if isinstance(item, dict)
    }
    if file_rows.get(path) != workflow:
        raise ValueError("workflow identity is not exactly present in manifest files")

    records = []
    for target in extract_focused_targets(data):
        module_name, module_path, attributes = _resolve_target(root, target)
        _git(root, "ls-files", "--error-unmatch", module_path)
        module_bytes = _git(root, "show", f"HEAD:{module_path}")
        module_blob = _git(root, "rev-parse", f"HEAD:{module_path}").decode().strip()
        if (root / module_path).read_bytes() != module_bytes:
            raise ValueError("focused module worktree bytes differ from HEAD")
        spec = importlib.util.spec_from_file_location(
            "_project_om_focused_" + sha256(module_path.encode()).hexdigest(),
            root / module_path,
        )
        if spec is None or spec.loader is None:
            raise ValueError("focused module has no import loader")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        resolved: Any = module
        for attribute in attributes:
            resolved = getattr(resolved, attribute)
        test_class = getattr(module, attributes[0])
        if not isinstance(test_class, type) or not issubclass(test_class, unittest.TestCase):
            raise ValueError("focused target does not resolve to a TestCase")
        if len(attributes) > 1 and not callable(resolved):
            raise ValueError("focused method is not callable")
        records.append({
            "target": target,
            "module": module_name,
            "path": module_path,
            "git_blob_sha": module_blob,
            "sha256": sha256(module_bytes).hexdigest(),
            "size_bytes": len(module_bytes),
        })
    result = {
        "schema_version": "1.0",
        "head": _git(root, "rev-parse", "HEAD^{commit}").decode().strip(),
        "tree": _git(root, "rev-parse", "HEAD^{tree}").decode().strip(),
        "workflow": workflow,
        "targets": records,
        "generic_discovery_used": False,
    }
    result["receipt_sha256"] = sha256(json.dumps(
        result, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()).hexdigest()
    return result


def main() -> None:
    result = verify_focused_targets(Path.cwd())
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
