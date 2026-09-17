"""Authenticate the complete repository-Python execution closure before spawn.

This binds inspected trusted-code execution to exact Git objects.  It is
provenance checking, not an untrusted-code sandbox or a signature scheme.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import Any
import ast
import json
import re
import stat
import subprocess


_HEX40 = re.compile(r"[0-9a-f]{40}")
REQUIRED_EXECUTION_ROOTS = frozenset({
    "examples/isolated_candidate_worker.py",
    "examples/run_institutional_evaluation.py",
})
# Compatibility/export for callers that construct a minimal authenticated tree.
# The loader derives and enforces the closure instead of trusting this constant.
REQUIRED_EXECUTION_PATHS = frozenset({
    "examples/isolated_candidate_worker.py",
    "examples/run_institutional_evaluation.py",
    "examples/self_improvement_cycle.py",
    "src/council/__init__.py",
    "src/council/execution_authority.py",
    "src/council/improvement_ledger.py",
    "src/council/institutional_ledger.py",
    "src/council/isolated_validation.py",
    "src/council/repository_trust.py",
    "src/council/self_improvement.py",
})


def _git(root: Path, *args: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(root), *args], check=True, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ).stdout


def _safe_path(value: Any) -> str:
    if (not isinstance(value, str) or not value or Path(value).is_absolute()
            or ".." in Path(value).parts or "\\" in value):
        raise ValueError("execution authority path must be repository-relative")
    return value


def _current_bytes(root: Path, relative: str) -> bytes:
    current = root
    for part in Path(relative).parts:
        current = current / part
        mode = current.lstat().st_mode
        if stat.S_ISLNK(mode):
            raise ValueError("execution authority path may not traverse a symlink")
    if not current.is_file():
        raise ValueError("execution authority path is not a regular file")
    return current.read_bytes()


def _exists_at_revision(root: Path, revision: str, path: str) -> bool:
    completed = subprocess.run(
        ["git", "-C", str(root), "cat-file", "-e", f"{revision}:{path}"],
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    return completed.returncode == 0


def _module_paths(module: str) -> tuple[str, ...]:
    """Return executable repository paths implied by one absolute import."""
    if not (module == "src" or module.startswith("src.")
            or module == "examples" or module.startswith("examples.")):
        return ()
    parts = module.split(".")
    result = []
    for index in range(1, len(parts)):
        result.append("/".join(parts[:index]) + "/__init__.py")
    result.extend(("/".join(parts) + ".py", "/".join(parts) + "/__init__.py"))
    return tuple(dict.fromkeys(result))


_DYNAMIC_IMPORT_MODULES = frozenset({"builtins", "importlib"})
_DYNAMIC_IMPORT_ATTRIBUTES = frozenset({"__import__", "import_module"})
_REFLECTIVE_CALLS = frozenset({"__import__", "eval", "exec", "globals", "locals"})


def _assigned_names(node: ast.AST) -> set[str]:
    if isinstance(node, ast.Name):
        return {node.id}
    if isinstance(node, (ast.Tuple, ast.List)):
        return set().union(*(_assigned_names(item) for item in node.elts))
    return set()


def _contains_name(node: ast.AST, names: frozenset[str] | set[str]) -> bool:
    return any(isinstance(item, ast.Name) and item.id in names for item in ast.walk(node))


def _reject_dynamic_import_syntax(path: str, tree: ast.AST) -> None:
    """Reject reflective import mechanisms before an authority can be minted.

    Protected execution is deliberately a small trusted-code profile.  Static
    imports remain eligible for exact closure derivation; reflective import
    APIs and aliases are not eligible because their dependency set cannot be
    established from the committed AST.
    """
    nodes = tuple(ast.walk(tree))
    for node in nodes:
        if isinstance(node, ast.Import):
            if any(
                alias.name.split(".", 1)[0] in _DYNAMIC_IMPORT_MODULES
                for alias in node.names
            ):
                raise ValueError(
                    f"dynamic imports are not allowed in execution closure: {path}"
                )
        elif isinstance(node, ast.ImportFrom):
            if (node.module or "").split(".", 1)[0] in _DYNAMIC_IMPORT_MODULES:
                raise ValueError(
                    f"dynamic imports are not allowed in execution closure: {path}"
                )

    # Track values obtained from reflective lookup or import attributes, then
    # reject calls through any alias.  Iterate so ``a = getattr(...); b = a``
    # is handled without trusting statement order or caller declarations.
    suspect_aliases: set[str] = set()
    assignments: list[tuple[set[str], ast.AST]] = []
    for node in nodes:
        if isinstance(node, (ast.Assign, ast.AnnAssign, ast.NamedExpr)):
            if isinstance(node, ast.Assign):
                targets = set().union(*(_assigned_names(item) for item in node.targets))
                value = node.value
            else:
                targets = _assigned_names(node.target)
                value = node.value
            assignments.append((targets, value))

    changed = True
    while changed:
        changed = False
        for targets, value in assignments:
            reflective_lookup = (
                isinstance(value, ast.Call)
                and isinstance(value.func, ast.Name)
                and value.func.id == "getattr"
            )
            import_attribute = (
                isinstance(value, ast.Attribute)
                and value.attr in _DYNAMIC_IMPORT_ATTRIBUTES
            )
            import_name = isinstance(value, ast.Name) and (
                value.id in _DYNAMIC_IMPORT_ATTRIBUTES
                or value.id in suspect_aliases
            )
            builtin_lookup = isinstance(value, ast.Subscript) and _contains_name(
                value, frozenset({"__builtins__"})
            )
            if (reflective_lookup or import_attribute or import_name or builtin_lookup):
                before = len(suspect_aliases)
                suspect_aliases.update(targets)
                changed = changed or len(suspect_aliases) != before

    for node in nodes:
        if not isinstance(node, ast.Call):
            continue
        if isinstance(node.func, ast.Name) and (
            node.func.id in _REFLECTIVE_CALLS or node.func.id in suspect_aliases
        ):
            raise ValueError(
                f"dynamic imports are not allowed in execution closure: {path}"
            )
        if (
            isinstance(node.func, ast.Attribute)
            and node.func.attr in _DYNAMIC_IMPORT_ATTRIBUTES
        ):
            raise ValueError(
                f"dynamic imports are not allowed in execution closure: {path}"
            )
        if (
            isinstance(node.func, ast.Call)
            and isinstance(node.func.func, ast.Name)
            and node.func.func.id == "getattr"
        ):
            raise ValueError(
                f"dynamic imports are not allowed in execution closure: {path}"
            )
        if isinstance(node.func, ast.Subscript) and _contains_name(
            node.func, frozenset({"__builtins__", "globals", "locals"})
        ):
            raise ValueError(
                f"dynamic imports are not allowed in execution closure: {path}"
            )


def _imports(path: str, source: bytes) -> tuple[str, ...]:
    try:
        tree = ast.parse(source, filename=path)
    except (SyntaxError, UnicodeDecodeError) as exc:
        raise ValueError(f"execution source is not parseable Python: {path}") from exc
    _reject_dynamic_import_syntax(path, tree)
    modules = []
    package = list(Path(path).with_suffix("").parts[:-1])
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                keep = max(0, len(package) - node.level + 1)
                prefix = package[:keep]
                module = ".".join((*prefix, *((node.module or "").split("."))))
            else:
                module = node.module or ""
            modules.append(module)
            # ``from package import module`` may load the named submodule.
            modules.extend(f"{module}.{alias.name}" for alias in node.names if alias.name != "*")
    return tuple(modules)


def _execution_closure(root: Path, revision: str) -> frozenset[str]:
    pending = list(REQUIRED_EXECUTION_ROOTS)
    seen: set[str] = set()
    while pending:
        path = pending.pop()
        if path in seen:
            continue
        if not _exists_at_revision(root, revision, path):
            raise ValueError(f"execution root/import missing from exact revision: {path}")
        seen.add(path)
        source = _git(root, "show", f"{revision}:{path}")
        for module in _imports(path, source):
            for candidate in _module_paths(module):
                if _exists_at_revision(root, revision, candidate) and candidate not in seen:
                    pending.append(candidate)
    return frozenset(seen)


@dataclass(frozen=True)
class ExecutionAuthority:
    root: Path
    revision: str
    manifest_path: str
    manifest_git_blob_sha: str
    manifest_sha256: str
    files: tuple[dict[str, Any], ...]

    @property
    def identities(self) -> tuple[dict[str, Any], ...]:
        return tuple(dict(row) for row in self.files)


def authenticate_execution_files(authority: ExecutionAuthority) -> tuple[dict[str, Any], ...]:
    """Recheck Git blob, recorded digest/size and mutable current bytes."""
    if not isinstance(authority, ExecutionAuthority):
        raise ValueError("verified ExecutionAuthority required")
    if {row["path"] for row in authority.files} != _execution_closure(
            authority.root, authority.revision):
        raise ValueError("execution authority no longer matches transitive closure")
    checked = []
    for row in authority.files:
        path = row["path"]
        blob = _git(authority.root, "rev-parse", f"{authority.revision}:{path}").decode().strip()
        committed = _git(authority.root, "show", f"{authority.revision}:{path}")
        current = _current_bytes(authority.root, path)
        if (blob != row["git_blob_sha"] or sha256(committed).hexdigest() != row["sha256"]
                or len(committed) != row["size_bytes"] or current != committed):
            raise ValueError(f"execution source identity mismatch: {path}")
        checked.append(dict(row))
    return tuple(checked)


def load_execution_authority(root: str | Path, *, revision: str,
                             manifest_path: str = "research/operations/execution-source-authority.json") -> ExecutionAuthority:
    root = Path(root).resolve(strict=True)
    manifest_path = _safe_path(manifest_path)
    resolved = _git(root, "rev-parse", "--verify", f"{revision}^{{commit}}").decode().strip()
    if not _HEX40.fullmatch(resolved) or resolved != revision:
        raise ValueError("execution source revision must be one exact commit SHA")
    manifest = _git(root, "show", f"{resolved}:{manifest_path}")
    manifest_blob = _git(root, "rev-parse", f"{resolved}:{manifest_path}").decode().strip()
    try:
        value = json.loads(manifest)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("invalid execution authority manifest") from exc
    if value.get("schema_version") != "4.0" or value.get("repository") != "dev091/Project-Om":
        raise ValueError("unsupported execution authority manifest")
    rows = value.get("execution_files")
    if not isinstance(rows, list):
        raise ValueError("execution_files must be a list")
    parsed, paths = [], set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"path", "git_blob_sha", "sha256", "size_bytes"}:
            raise ValueError("invalid execution file identity")
        path = _safe_path(row["path"])
        if path in paths or not _HEX40.fullmatch(row["git_blob_sha"]):
            raise ValueError("duplicate or invalid execution file identity")
        if (not isinstance(row["sha256"], str) or len(row["sha256"]) != 64
                or type(row["size_bytes"]) is not int or row["size_bytes"] < 1):
            raise ValueError("invalid execution file digest or size")
        paths.add(path); parsed.append(dict(row))
    closure = _execution_closure(root, resolved)
    if paths != closure:
        missing, extra = sorted(closure - paths), sorted(paths - closure)
        raise ValueError(f"execution manifest does not bind transitive closure; missing={missing}, extra={extra}")
    work_manifest = _current_bytes(root, manifest_path)
    if work_manifest != manifest:
        raise ValueError("current execution authority manifest differs from source revision")
    authority = ExecutionAuthority(
        root, resolved, manifest_path, manifest_blob, sha256(manifest).hexdigest(), tuple(parsed)
    )
    authenticate_execution_files(authority)
    return authority
