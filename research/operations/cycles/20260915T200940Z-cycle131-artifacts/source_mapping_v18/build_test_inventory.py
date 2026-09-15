from __future__ import annotations

import ast
import hashlib
import json
import pathlib
import sys


EXECUTION_SOURCE_COMMIT = "921081973d39c380ccfdd92c2edb98348bd89d89"
EXECUTION_SOURCE_TREE = "6cb7a9efed0f63046c3c2c54588d635ea498d204"
TESTS_TREE = "6900dbc40b2a45bd7322dde138179c5b6730821c"
COMMAND = "python3 -m unittest discover -s tests -q"


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def git_tree(entries: list[dict[str, object]]) -> str:
    payload = b"".join(
        b"100644 " + str(entry["path"]).encode("utf-8") + b"\0"
        + bytes.fromhex(str(entry["git_blob_sha1"]))
        for entry in entries
    )
    return hashlib.sha1(
        b"tree " + str(len(payload)).encode("ascii") + b"\0" + payload
    ).hexdigest()


def build(tests: pathlib.Path) -> dict[str, object]:
    files: list[dict[str, object]] = []
    for path in sorted(tests.glob("test_*.py"), key=lambda item: item.name.encode("utf-8")):
        raw = path.read_bytes()
        parsed = ast.parse(raw, filename=path.name)
        definitions: list[str] = []
        for node in parsed.body:
            if not isinstance(node, ast.ClassDef):
                continue
            for member in node.body:
                if (
                    isinstance(member, (ast.FunctionDef, ast.AsyncFunctionDef))
                    and member.name.startswith("test_")
                ):
                    definitions.append(f"{node.name}.{member.name}")
        definitions.sort(key=lambda item: item.encode("utf-8"))
        files.append({
            "git_blob_sha1": git_blob(raw),
            "mode": "100644",
            "path": path.name,
            "test_definitions": definitions,
        })
    actual_tree = git_tree(files)
    if actual_tree != TESTS_TREE:
        raise SystemExit(f"tests tree mismatch: {actual_tree}")
    return {
        "command": COMMAND,
        "command_sha256": hashlib.sha256(COMMAND.encode("utf-8")).hexdigest(),
        "command_target_git_tree_sha1": TESTS_TREE,
        "command_target_path": "tests",
        "execution_source_commit": EXECUTION_SOURCE_COMMIT,
        "execution_source_tree": EXECUTION_SOURCE_TREE,
        "files": files,
        "schema": "project-om.repository-test-inventory.v18",
    }


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: build_test_inventory.py TESTS_DIRECTORY OUTPUT_JSON")
    output = pathlib.Path(sys.argv[2])
    raw = (json.dumps(build(pathlib.Path(sys.argv[1])), sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
    output.write_bytes(raw)
    print(json.dumps({"bytes": len(raw), "git_blob_sha1": git_blob(raw), "sha256": hashlib.sha256(raw).hexdigest()}))
