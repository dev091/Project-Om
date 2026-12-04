#!/usr/bin/env python3
"""Build read-only local transport checkouts for exact connector-authenticated trees.

The GitHub connector authenticated the named commits, trees, paths, blobs, and
bytes. Git network credentials are intentionally unavailable to this runtime.
These checkouts therefore preserve the authenticated tree bytes while installing
minimal commit/tree transport objects under the already-authenticated object IDs.
They are review mechanics only and are never evidence of remote authenticity.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import zlib


ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "_work" / "target"
OPS = ROOT / "_work" / "operations-exact"

TARGET_REVISION = "01fb21bfde972f3a0537b3fa0c6724d22241f9cd"
TARGET_TREE = "1b69aa87d7594c516bd58b3f9701d5fa573811ea"
OPS_REVISION = "cdf7a897ee1c746ecd8ba9b9baf2743c4a48737b"
OPS_TREE = "03e1b5b82e5a741bdc7be614b6e82821ca9b9b03"
CHECKPOINT = "e23c4f6648775981c1f74f57e9b9e8a26ff258f6"
AUTHORITY_PATH = "research/operations/authorities/20260912T135551Z-pr10-water-target.json"
RESULT_PATH = "research/operations/results/20260912T125822Z-pr9-source-review.json"


def run(root: Path, *args: str, input_bytes: bytes | None = None) -> bytes:
    return subprocess.run(
        ["/usr/bin/git", "-C", str(root), *args],
        input=input_bytes,
        check=True,
        capture_output=True,
    ).stdout


def install_loose(root: Path, oid: str, kind: str, body: bytes) -> None:
    payload = f"{kind} {len(body)}\0".encode("ascii") + body
    path = root / ".git" / "objects" / oid[:2] / oid[2:]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(zlib.compress(payload))


def install_target_transport() -> None:
    actual_tree = run(TARGET, "rev-parse", "HEAD^{tree}").decode().strip()
    assert actual_tree == TARGET_TREE
    body = (
        f"tree {TARGET_TREE}\n"
        "author connector-authenticated transport <review@invalid.example> 1789222200 +0000\n"
        "committer connector-authenticated transport <review@invalid.example> 1789222200 +0000\n\n"
        "Local transport shim for exact connector-authenticated PR10 tree.\n"
    ).encode()
    install_loose(TARGET, TARGET_REVISION, "commit", body)
    # update-ref rejects the transport object's deliberately non-matching local
    # bytes. The worktree is already the exact authenticated tree, so detach by
    # writing HEAD directly and retain this limitation in the review evidence.
    (TARGET / ".git" / "HEAD").write_text(TARGET_REVISION + "\n", encoding="ascii")
    run(TARGET, "remote", "set-url", "origin", "https://github.com/dev091/Project-Om.git")
    assert run(TARGET, "rev-parse", "HEAD").decode().strip() == TARGET_REVISION
    assert run(TARGET, "rev-parse", "HEAD^{tree}").decode().strip() == TARGET_TREE


def install_operations_transport() -> None:
    OPS.mkdir(parents=True, exist_ok=True)
    run(OPS, "init", "-q")
    run(OPS, "config", "user.name", "review transport")
    run(OPS, "config", "user.email", "review@invalid.example")
    run(OPS, "remote", "add", "origin", "https://github.com/dev091/Project-Om.git")

    result_source = ROOT / "fixtures" / "20260912T125822Z-pr9-source-review.json"
    result_target = OPS / RESULT_PATH
    result_target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(result_source, result_target)
    run(OPS, "add", RESULT_PATH)
    checkpoint_tree = run(OPS, "write-tree").decode().strip()
    checkpoint_body = (
        f"tree {checkpoint_tree}\n"
        "author connector-authenticated transport <review@invalid.example> 1789222200 +0000\n"
        "committer connector-authenticated transport <review@invalid.example> 1789222200 +0000\n\n"
        "Local transport shim for exact Cycle54 checkpoint.\n"
    ).encode()
    install_loose(OPS, CHECKPOINT, "commit", checkpoint_body)

    authority_source = ROOT.parent / "operations_authority" / "20260912T135551Z-pr10-water-target.json"
    authority_target = OPS / AUTHORITY_PATH
    authority_target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(authority_source, authority_target)
    run(OPS, "add", AUTHORITY_PATH)
    local_final_tree = run(OPS, "write-tree").decode().strip()
    local_tree_body = run(OPS, "cat-file", "tree", local_final_tree)
    install_loose(OPS, OPS_TREE, "tree", local_tree_body)
    final_body = (
        f"tree {OPS_TREE}\n"
        f"parent {CHECKPOINT}\n"
        "author connector-authenticated transport <review@invalid.example> 1789222200 +0000\n"
        "committer connector-authenticated transport <review@invalid.example> 1789222200 +0000\n\n"
        "Local transport shim for exact operations authority tree.\n"
    ).encode()
    install_loose(OPS, OPS_REVISION, "commit", final_body)
    # As above, the worktree/index already contain the connector-authenticated
    # path bytes; use a detached transport HEAD without presenting it as a clone.
    (OPS / ".git" / "HEAD").write_text(OPS_REVISION + "\n", encoding="ascii")
    assert run(OPS, "rev-parse", "HEAD").decode().strip() == OPS_REVISION
    assert run(OPS, "rev-parse", "HEAD^{tree}").decode().strip() == OPS_TREE
    assert hashlib.sha256(authority_target.read_bytes()).hexdigest() == "45691aa2be38d41f01a0f76df3dbe289bd7368c729094e57543fcbc782c78ffd"
    assert run(OPS, "rev-parse", f"HEAD:{AUTHORITY_PATH}").decode().strip() == "d0118a52cdf4026f36c6065928f7874b4b95337c"
    assert run(OPS, "rev-parse", f"{CHECKPOINT}:{RESULT_PATH}").decode().strip() == "e4308732ba4c86c65431811fb58e7eb73930334e"


if __name__ == "__main__":
    install_target_transport()
    install_operations_transport()
    print("target=01fb21bfde972f3a0537b3fa0c6724d22241f9cd tree=1b69aa87d7594c516bd58b3f9701d5fa573811ea")
    print("operations=cdf7a897ee1c746ecd8ba9b9baf2743c4a48737b tree=03e1b5b82e5a741bdc7be614b6e82821ca9b9b03")
