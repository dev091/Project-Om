#!/usr/bin/env python3
"""Repository-backed verifier for the non-authenticating integration-mode packet.

This verifier treats Git objects as the source of repository identity.  Contract
fields are claims to check, never authority.  It deliberately does not merge,
authenticate publisher material, or promote any Project Om gate.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager, nullcontext
import hashlib
import importlib.machinery
import json
import marshal
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import types
from typing import Any, Mapping
import unicodedata


SHA1 = re.compile(r"^[0-9a-f]{40}$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")
GIT_EXECUTABLE = "/usr/bin/git"
GIT_FIXED_ENV = {
    "HOME": "/nonexistent-project-om-git-home",
    "LANG": "C",
    "LC_ALL": "C",
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_CONFIG_GLOBAL": "/dev/null",
    "GIT_CONFIG_SYSTEM": "/dev/null",
    "GIT_CONFIG_COUNT": "0",
    "GIT_NO_REPLACE_OBJECTS": "1",
    "GIT_TERMINAL_PROMPT": "0",
}
GIT_OBJECT_GRAPH_ENV_PREFIXES = (
    "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_COMMON_DIR", "GIT_CONFIG_COUNT",
    "GIT_CONFIG_GLOBAL", "GIT_CONFIG_KEY_", "GIT_CONFIG_SYSTEM",
    "GIT_CONFIG_VALUE_", "GIT_DIR", "GIT_GRAFT_FILE", "GIT_NAMESPACE",
    "GIT_NO_REPLACE_OBJECTS", "GIT_OBJECT_DIRECTORY", "GIT_REPLACE_REF_BASE",
    "GIT_SHALLOW_FILE", "GIT_WORK_TREE",
)
CONTRACT_KEYS = {
    "schema", "status", "decision", "authority", "candidate_base", "scope",
    "frozen_revisions", "integration_verifier", "workflow", "topology_options",
    "operations_history_anchor", "checkpoint_prefix_introduction_boundary",
    "negative_evidence", "bounded_approvals",
    "unresolved_dissent", "gates", "falsification_conditions",
}
REVISION_KEYS = {"commit", "tree", "parents", "manifest"}
MANIFEST_KEYS = {
    "path", "git_blob_sha1", "bytes", "sha256", "blob_count", "canonicalization",
}
IDENTITY_KEYS = {"path", "mode", "blob", "size"}
ALLOWED_MANIFEST_NAMES = {"main", "pr3", "pr105", "pr106", "pr107", "pr122"}
DIRECT_REF_KEYS = {
    "review_state", "new_commit", "required_head_commit", "required_head_tree",
    "evidence_reuse", "fresh_checks_required",
}
TWO_PARENT_MERGE_KEYS = {
    "review_state", "new_commit", "required_ordered_parents", "required_result_tree",
    "evidence_reuse", "fresh_checks_required",
}
SCOPE_PURPOSE = (
    "Repository-backed integration topology verification with a closed executed-runtime "
    "receipt; no integration carrier is created."
)
MANIFEST_CANONICALIZATION = (
    "UTF-8 compact JSON array + LF; entries sorted by path; keys path/mode/blob/size"
)
SCOPED_EVIDENCE_KEYS = {
    "scope", "cycle", "pr", "head", "result", "reason", "operations_commit",
    "checkpoint_path", "checkpoint_blob", "checkpoint_bytes",
}
OPERATIONS_HISTORY_ANCHOR_KEYS = {
    "commit", "canonical_ref", "required_lineage", "merge_policy",
    "record_completeness_through_cycle",
}
OPERATIONS_HISTORY_ANCHOR = {
    "commit": "e1ced4b06601bee0b7e85ef44533e2f6315a5369",
    "canonical_ref": "refs/remotes/origin/om-research-operations",
    "required_lineage": "FIRST_PARENT_ONLY",
    "merge_policy": "REJECT_ANY_MULTIPLE_PARENT_COMMIT_ON_REQUIRED_PREFIX",
    "record_completeness_through_cycle": 225,
}
CHECKPOINT_PREFIX_BOUNDARY_KEYS = {
    "parent_commit", "parent_root_tree", "parent_prefix_tree",
    "child_commit", "child_root_tree", "child_prefix_path",
    "child_prefix_mode", "child_prefix_type", "child_prefix_tree",
}
CHECKPOINT_PREFIX_BOUNDARY = {
    "parent_commit": "446be29b2a8c67851bd4aa581845d1524f9a22b9",
    "parent_root_tree": "9c3c9f634f8ea5d4eb87a6382b4783ed2babf8ae",
    "parent_prefix_tree": None,
    "child_commit": "c06e701219a40959e32169b3708afbdd73ea736b",
    "child_root_tree": "454c1cd9b7f8172d3f91034ee9de74ac2a1d199d",
    "child_prefix_path": "research/operations/cycles",
    "child_prefix_mode": "040000",
    "child_prefix_type": "tree",
    "child_prefix_tree": "e031cc042f16762d2ac8ac1ecc7c72591122ea95",
}
DIRECT_REF_NON_PROMOTIONAL = {
    "review_state": "ELIGIBLE_FOR_INDEPENDENT_REVIEW_NOT_ACCEPTED",
    "new_commit": False,
    "required_head_commit": "75d1caba89e907d8750914535a0ac458503d2269",
    "required_head_tree": "89919990b20d6e9b3e9bd0a9bc3e201b67541f52",
    "evidence_reuse": "ONLY_EVIDENCE_EXACTLY_BOUND_TO_PR122_COMMIT_AND_TREE",
    "fresh_checks_required": True,
}
TWO_PARENT_MERGE_NON_PROMOTIONAL = {
    "review_state": "ELIGIBLE_FOR_INDEPENDENT_REVIEW_NOT_ACCEPTED",
    "new_commit": True,
    "required_ordered_parents": [
        "d2800e79b6cea92058e587e860553d44f3442fcf",
        "75d1caba89e907d8750914535a0ac458503d2269",
    ],
    "required_result_tree": "89919990b20d6e9b3e9bd0a9bc3e201b67541f52",
    "evidence_reuse": "NONE_FOR_NEW_MERGE_COMMIT",
    "fresh_checks_required": True,
}
SEMANTIC_LEDGER_SHA256 = {
    "negative_evidence": "c0d0d1a4ef28b7d9166ed95a534325bfe62437cf439c58f6408b59471ab1e423",
    "bounded_approvals": "74b1fe44b0bf9229cb3d433dc3abb2cb02c9658c129912e21a2d67ffec237125",
    "unresolved_dissent": "ee2d1523485a16f82f0530233abeb8e4d9b7c8755b4d073ef78c1e36e014d9f7",
    "falsification_conditions": "e7cdbb9914dd7508d0987961009638214aabe5b2dd98df563eafa15851635f84",
}

MAX_ANCESTRY_NODES = 2048
MAX_ANCESTRY_EDGES = 4096
MAX_ANCESTRY_GIT_QUERIES = 8192
MAX_ANCESTRY_SECONDS = 20
DERIVED_LEDGER_FIRST_CYCLE = 197
CHECKPOINT_PREFIX = "research/operations/cycles/"
CHECKPOINT_PATH = re.compile(
    r"^research/operations/cycles/"
    r"(?P<stamp>[0-9]{8}T[0-9]{6}Z)-cycle(?P<cycle>[0-9]+)-"
    r"pr(?P<pr>[0-9]+)-[a-z0-9]+(?:-[a-z0-9]+)*[.]md$"
)
LEGACY_PREFIX_BASELINE_COUNT = 221
LEGACY_PREFIX_BASELINE_BYTES = 2_753_449
LEGACY_PREFIX_BASELINE_SHA256 = (
    "b838508c2dde7a5609b1981183f7d429d56e828eca37340651a5da077033a01a"
)
CHECKPOINT_CONTAINER_BASELINE_COUNT = 96
CHECKPOINT_CONTAINER_BASELINE_SHA256 = (
    "91934911ed60149d175bbb61e406a7da54b89a4d44fd05d0cd2cbe5ae45326e0"
)
CHECKPOINT_CONTAINER_PATH = re.compile(
    r"^research/operations/cycles/"
    r"[0-9]{8}T[0-9]{6}Z-cycle[0-9]+-"
    r"(?:artifacts|root-finalization|start)$"
)
CHECKPOINT_CYCLE_ID = re.compile(
    r"^(?P<stamp>[0-9]{8}T[0-9]{6}Z)-cycle(?P<cycle>[0-9]+)$"
)
EXACT_FAILURE_LIFECYCLE = "FAILED_AFTER_SINGLE_DIAGNOSED_RECOVERY"
EXACT_FAILURE_LIFECYCLE_CHECKPOINTS = {
    217: {
        "path": "research/operations/cycles/20260919T073030Z-cycle217-pr155-legacy-prefix-failed.md",
        "pr": 155,
        "operations_commit": "7f9a9960e8b8ee3d71f9ade5e61cb8571c046ac7",
        "blob": "b540f544a044aa7484121224d45d5487db780ccb",
    },
    218: {
        "path": "research/operations/cycles/20260919T080643Z-cycle218-pr157-legacy-baseline-failed.md",
        "pr": 157,
        "operations_commit": "2d147a1b22c72b63f6fd6be5dc3fd32dbc8cc612",
        "blob": "340884213355fc14b09b8860a42842a6ad2261a5",
    },
    219: {
        "path": "research/operations/cycles/20260919T082858Z-cycle219-pr159-historical-identity-failed.md",
        "pr": 159,
        "operations_commit": "f68ffd0b45fb4990852b78ab1fdf6ef7472427d2",
        "blob": "1c658e2d3bb07f6976bfa490895e8857a74d2484",
    },
    220: {
        "path": "research/operations/cycles/20260919T092045Z-cycle220-pr161-prefix-boundary-failed.md",
        "pr": 161,
        "operations_commit": "4e4c0df2f6adf25ca6bb784d9ce2763184e4874b",
        "blob": "b2bd483505ff14690799e08ffc57844edefa6ce4",
    },
    221: {
        "path": "research/operations/cycles/20260919T102121Z-cycle221-pr163-verdict-schema-failed.md",
        "pr": 163,
        "operations_commit": "a70e138abc42c24736e7a3da0aabba453d85dff7",
        "blob": "c25cfd6bb02be4f0c11e07727281fa534a126333",
    },
    222: {
        "path": "research/operations/cycles/20260919T111007Z-cycle222-pr165-verifier-identity-failed.md",
        "pr": 165,
        "operations_commit": "5d1a67d3d0c4ce70dee5e865666c3abdbd41a8b1",
        "blob": "3c34b8ee0c32f39acf068b626c1ead91a4a8040c",
    },
}
EXACT_REVIEW_LIFECYCLE_CHECKPOINTS = {
    223: {
        "path": "research/operations/cycles/20260919T115509Z-cycle223-pr166-verifier-size-type-rejected.md",
        "pr": 166,
        "operations_commit": "6dbe84c43407436b51cd5abf9812e6c3d0fa0c67",
        "blob": "fde5be30c46205267f675ebdd91a0006c303e30a",
        "lifecycle": "COMPLETED_REVIEWED_REJECTED",
        "verdict": "REJECT_VERIFIER_SIZE_TYPE_CONFUSION",
    },
    224: {
        "path": "research/operations/cycles/20260919T122928Z-cycle224-pr168-schema-type-closure-reviewed.md",
        "pr": 168,
        "operations_commit": "9b26ea052dbce9f885b924b1d5c3f87393e48bb3",
        "blob": "ac95e3564abb3d5e65e03b9a85581702c93a4392",
        "lifecycle": "COMPLETED_REVIEWED_BOUNDED_PASS",
        "verdict": "PASS_BOUNDED_SCHEMA_TYPE_CLOSURE",
    },
    225: {
        "path": "research/operations/cycles/20260919T130134Z-cycle225-pr168-integration-boundary-rejected.md",
        "pr": 168,
        "operations_commit": "e1ced4b06601bee0b7e85ef44533e2f6315a5369",
        "blob": "32ceacb04185cf3b47bfb918b93d99d3830db360",
        "lifecycle": "COMPLETED_REVIEWED_REJECTED",
        "verdict": "REJECT_INTEGRATION_BOUNDARY_STALE_LEDGER_AND_UNBOUND_PR168_CARRIER",
    },
}
CHECKPOINT_DECLARED_PR_PATTERNS = (
    re.compile(r"^- Single recovery candidate: draft PR #(?P<pr>[0-9]+)(?:,| |$)"),
    re.compile(r"^- Recovery candidate: (?:Draft|draft) PR #(?P<pr>[0-9]+)(?:,| |$)"),
    re.compile(r"^- Final candidate: (?:Draft|draft) PR #(?P<pr>[0-9]+)(?:,| |$)"),
    re.compile(r"^- Candidate: (?:Draft|draft) PR #(?P<pr>[0-9]+)(?:,| |$)"),
    re.compile(r"^- Output: (?:Draft|draft) PR #(?P<pr>[0-9]+)(?:,| |$)"),
    re.compile(r"^# Cycle [0-9]+ .+ PR #(?P<pr>[0-9]+)(?: |$)"),
    re.compile(r"^Draft PR #(?P<pr>[0-9]+) is (?:a |an )"),
    re.compile(
        r"^- \*\*Output:\*\* initial PR #[0-9]+ and sole diagnosed recovery "
        r"PR #(?P<pr>[0-9]+)$"
    ),
    re.compile(r"^## Sole diagnosed recovery — PR #(?P<pr>[0-9]+)$"),
)
MAX_CHECKPOINT_BYTES = 128 * 1024
MAX_CHECKPOINT_DECLARATIONS = len(CHECKPOINT_DECLARED_PR_PATTERNS)
MAX_SNAPSHOT_FILES = 100_000
MAX_SNAPSHOT_BYTES = 512 * 1024 * 1024
MAX_SNAPSHOT_ENTRIES = 125_000
MAX_SNAPSHOT_DEPTH = 32
MAX_SNAPSHOT_PATH_BYTES = 4096
MAX_SNAPSHOT_CONSTRUCTION_SECONDS = 20
MAX_SNAPSHOT_IDENTITY_RECHECK_SECONDS = 20
MAX_SNAPSHOT_GIT_QUERY_INTERVAL_SECONDS = 20
MAX_SNAPSHOT_AGGREGATE_SECONDS = 60
MAX_SNAPSHOT_PHASE_RUNS = 4096
MAX_SNAPSHOT_GIT_QUERIES = 16384
MAX_SNAPSHOT_GIT_QUERY_INTERVALS = MAX_SNAPSHOT_GIT_QUERIES
SNAPSHOT_COPY_CHUNK_BYTES = 1024 * 1024
MAX_SNAPSHOT_SHARED_ENTRIES = 1_000_000
MAX_SNAPSHOT_SHARED_FILES = 800_000
MAX_SNAPSHOT_SHARED_BYTES = 4 * MAX_SNAPSHOT_BYTES
MAX_CHECKPOINT_INDEX_COMMITS = MAX_ANCESTRY_NODES
MAX_CHECKPOINT_INDEX_ENTRIES = 1_000_000
MAX_CHECKPOINT_INDEX_PATHS = 1_000_000
MAX_CHECKPOINT_INDEX_PATH_BYTES = MAX_SNAPSHOT_PATH_BYTES
MAX_CHECKPOINT_INDEX_OUTPUT_BYTES = 128 * 1024 * 1024
MAX_CHECKPOINT_INDEX_INPUT_BYTES = 2 * 1024 * 1024
MAX_CHECKPOINT_INDEX_RETAINED_BYTES = 256 * 1024 * 1024
MAX_CHECKPOINT_INDEX_GIT_QUERIES = MAX_CHECKPOINT_INDEX_COMMITS
MAX_CHECKPOINT_INDEX_DEPTH = MAX_SNAPSHOT_DEPTH
MAX_CHECKPOINT_INDEX_SECONDS = MAX_ANCESTRY_SECONDS
CHECKPOINT_DECLARATION_NORMALIZED_LABELS = (
    "- single recovery candidate:",
    "- recovery candidate:",
    "- final candidate:",
    "- candidate:",
    "- output:",
    "- **output:**",
    "## sole diagnosed recovery",
)
FORBIDDEN_RESOLUTION_METADATA = (
    "info/grafts",
    "objects/info/alternates",
    "objects/info/http-alternates",
)


class SnapshotWorkBudget:
    """Closed phase deadlines plus one aggregate deterministic work ledger."""

    PHASES = (
        "construction",
        "identity_recheck",
        "git_query_interval",
    )

    def __init__(
        self,
        *,
        max_construction_seconds: int = MAX_SNAPSHOT_CONSTRUCTION_SECONDS,
        max_identity_recheck_seconds: int = MAX_SNAPSHOT_IDENTITY_RECHECK_SECONDS,
        max_git_query_interval_seconds: int = MAX_SNAPSHOT_GIT_QUERY_INTERVAL_SECONDS,
        max_aggregate_seconds: int = MAX_SNAPSHOT_AGGREGATE_SECONDS,
        max_entries: int = MAX_SNAPSHOT_SHARED_ENTRIES,
        max_files: int = MAX_SNAPSHOT_SHARED_FILES,
        max_bytes: int = MAX_SNAPSHOT_SHARED_BYTES,
        max_git_queries: int = MAX_SNAPSHOT_GIT_QUERIES,
        max_phase_runs: int = MAX_SNAPSHOT_PHASE_RUNS,
        max_git_query_intervals: int = MAX_SNAPSHOT_GIT_QUERY_INTERVALS,
    ) -> None:
        values = {
            "construction_seconds": (
                max_construction_seconds, MAX_SNAPSHOT_CONSTRUCTION_SECONDS
            ),
            "identity_recheck_seconds": (
                max_identity_recheck_seconds, MAX_SNAPSHOT_IDENTITY_RECHECK_SECONDS
            ),
            "git_query_interval_seconds": (
                max_git_query_interval_seconds, MAX_SNAPSHOT_GIT_QUERY_INTERVAL_SECONDS
            ),
            "aggregate_seconds": (
                max_aggregate_seconds, MAX_SNAPSHOT_AGGREGATE_SECONDS
            ),
            "entries": (max_entries, MAX_SNAPSHOT_SHARED_ENTRIES),
            "files": (max_files, MAX_SNAPSHOT_SHARED_FILES),
            "bytes": (max_bytes, MAX_SNAPSHOT_SHARED_BYTES),
            "git_queries": (max_git_queries, MAX_SNAPSHOT_GIT_QUERIES),
            "phase_runs": (max_phase_runs, MAX_SNAPSHOT_PHASE_RUNS),
            "git_query_intervals": (
                max_git_query_intervals, MAX_SNAPSHOT_GIT_QUERY_INTERVALS
            ),
        }
        for label, (value, maximum) in values.items():
            require(type(value) is int, "GIT_SNAPSHOT_BUDGET_TYPE_INVALID:" + label)
            require(
                1 <= value <= maximum,
                "GIT_SNAPSHOT_BUDGET_OUT_OF_RANGE:" + label,
            )
        self.phase_limits = {
            "construction": max_construction_seconds,
            "identity_recheck": max_identity_recheck_seconds,
            "git_query_interval": max_git_query_interval_seconds,
        }
        self.max_aggregate_seconds = max_aggregate_seconds
        self.max_entries = max_entries
        self.max_files = max_files
        self.max_bytes = max_bytes
        self.max_git_queries = max_git_queries
        self.max_phase_runs = max_phase_runs
        require(
            max_git_query_intervals == max_git_queries,
            "GIT_SNAPSHOT_QUERY_INTERVAL_LIMIT_MISMATCH",
        )
        self.max_git_query_intervals = max_git_query_intervals
        self.aggregate_started = time.monotonic()
        self.phase_started = self.aggregate_started
        self.current_phase = "construction"
        self.phase_runs = {name: 0 for name in self.PHASES}
        self.phase_runs[self.current_phase] = 1
        self.phase_entries = {name: 0 for name in self.PHASES}
        self.phase_files = {name: 0 for name in self.PHASES}
        self.phase_bytes = {name: 0 for name in self.PHASES}
        self.phase_git_queries = {name: 0 for name in self.PHASES}
        self.entries = 0
        self.files = 0
        self.bytes = 0
        self.git_queries = 0
        self.git_query_intervals = 0

    def begin_phase(self, phase: str) -> None:
        require(phase in self.PHASES, "GIT_SNAPSHOT_PHASE_INVALID")
        require(
            phase != "git_query_interval",
            "GIT_SNAPSHOT_QUERY_INTERVAL_ENTRYPOINT_REQUIRED",
        )
        now = time.monotonic()
        require(
            now - self.aggregate_started < self.max_aggregate_seconds,
            "GIT_SNAPSHOT_AGGREGATE_TIME_BUDGET_EXCEEDED",
        )
        self.current_phase = phase
        self.phase_started = now
        self.phase_runs[phase] += 1
        require(
            self.phase_runs[phase] <= self.max_phase_runs,
            "GIT_SNAPSHOT_PHASE_RUN_BUDGET_EXCEEDED:" + phase,
        )

    def begin_git_query_interval(self) -> None:
        """Start one query interval without conflating it with a phase run."""
        require(
            self.git_query_intervals == self.git_queries,
            "GIT_SNAPSHOT_QUERY_INTERVAL_ACCOUNTING_MISMATCH",
        )
        now = time.monotonic()
        require(
            now - self.aggregate_started < self.max_aggregate_seconds,
            "GIT_SNAPSHOT_AGGREGATE_TIME_BUDGET_EXCEEDED",
        )
        if self.current_phase != "git_query_interval":
            self.phase_runs["git_query_interval"] += 1
            require(
                self.phase_runs["git_query_interval"] <= self.max_phase_runs,
                "GIT_SNAPSHOT_PHASE_RUN_BUDGET_EXCEEDED:git_query_interval",
            )
        self.current_phase = "git_query_interval"
        self.phase_started = now
        self.git_query_intervals += 1
        require(
            self.git_query_intervals <= self.max_git_query_intervals,
            "GIT_SNAPSHOT_GIT_QUERY_INTERVAL_BUDGET_EXCEEDED",
        )

    def check(self) -> None:
        now = time.monotonic()
        require(
            now - self.aggregate_started < self.max_aggregate_seconds,
            "GIT_SNAPSHOT_AGGREGATE_TIME_BUDGET_EXCEEDED",
        )
        require(
            now - self.phase_started < self.phase_limits[self.current_phase],
            "GIT_SNAPSHOT_PHASE_TIME_BUDGET_EXCEEDED:" + self.current_phase,
        )

    def remaining_seconds(self) -> float:
        self.check()
        now = time.monotonic()
        phase_remaining = self.phase_limits[self.current_phase] - (
            now - self.phase_started
        )
        aggregate_remaining = self.max_aggregate_seconds - (
            now - self.aggregate_started
        )
        remaining = min(phase_remaining, aggregate_remaining)
        require(
            remaining > 0,
            "GIT_SNAPSHOT_PHASE_TIME_BUDGET_EXCEEDED:" + self.current_phase,
        )
        return remaining

    def observe_entry(self, *, is_file: bool, byte_count: int = 0) -> None:
        self.check()
        require(type(byte_count) is int and byte_count >= 0,
                "GIT_SNAPSHOT_OBSERVED_BYTE_COUNT_INVALID")
        self.entries += 1
        self.phase_entries[self.current_phase] += 1
        require(
            self.entries <= self.max_entries,
            "GIT_SNAPSHOT_SHARED_ENTRY_BUDGET_EXCEEDED",
        )
        if is_file:
            self.files += 1
            self.bytes += byte_count
            self.phase_files[self.current_phase] += 1
            self.phase_bytes[self.current_phase] += byte_count
            require(
                self.files <= self.max_files,
                "GIT_SNAPSHOT_SHARED_FILE_BUDGET_EXCEEDED",
            )
            require(
                self.bytes <= self.max_bytes,
                "GIT_SNAPSHOT_SHARED_BYTE_BUDGET_EXCEEDED",
            )

    def observe_git_query(self) -> None:
        self.check()
        require(
            self.current_phase == "git_query_interval",
            "GIT_SNAPSHOT_QUERY_OUTSIDE_QUERY_PHASE",
        )
        require(
            self.git_query_intervals == self.git_queries + 1,
            "GIT_SNAPSHOT_QUERY_INTERVAL_ACCOUNTING_MISMATCH",
        )
        self.git_queries += 1
        self.phase_git_queries[self.current_phase] += 1
        require(
            self.git_queries <= self.max_git_queries,
            "GIT_SNAPSHOT_GIT_QUERY_BUDGET_EXCEEDED",
        )
        require(
            self.git_queries == self.git_query_intervals,
            "GIT_SNAPSHOT_QUERY_INTERVAL_ACCOUNTING_MISMATCH",
        )

    def receipt(self) -> dict[str, Any]:
        self.check()
        require(
            self.git_query_intervals == self.git_queries,
            "GIT_SNAPSHOT_QUERY_INTERVAL_ACCOUNTING_MISMATCH",
        )
        return {
            "entries": self.entries,
            "files": self.files,
            "bytes": self.bytes,
            "git_queries": self.git_queries,
            "git_query_intervals": self.git_query_intervals,
            "phase_runs": dict(self.phase_runs),
            "phase_entries": dict(self.phase_entries),
            "phase_files": dict(self.phase_files),
            "phase_bytes": dict(self.phase_bytes),
            "phase_git_queries": dict(self.phase_git_queries),
            "limits": {
                "max_entries": self.max_entries,
                "max_files": self.max_files,
                "max_bytes": self.max_bytes,
                "max_git_queries": self.max_git_queries,
                "max_phase_runs": self.max_phase_runs,
                "max_git_query_intervals": self.max_git_query_intervals,
                "max_construction_seconds": self.phase_limits["construction"],
                "max_identity_recheck_seconds": (
                    self.phase_limits["identity_recheck"]
                ),
                "max_git_query_interval_seconds": (
                    self.phase_limits["git_query_interval"]
                ),
                "max_aggregate_seconds": self.max_aggregate_seconds,
                "wall_time_semantics": (
                    "PHASE_AND_AGGREGATE_EXCLUSIVE_ELAPSED_LT_LIMIT"
                ),
            },
        }

class StableGitDirectory:
    """Opened source Git directory plus one private, closed metadata snapshot."""

    def __init__(self, repo: Path) -> None:
        self.repo = repo
        self.path = repo / ".git"  # diagnostics only; never used as a copy source
        repo_flags = os.O_RDONLY | os.O_CLOEXEC | os.O_DIRECTORY
        if hasattr(os, "O_NOFOLLOW"):
            repo_flags |= os.O_NOFOLLOW
        try:
            self.repo_fd = os.open(repo, repo_flags)
        except OSError as exc:
            raise VerificationError("DEDICATED_GIT_DIRECTORY_REQUIRED") from exc
        try:
            initial = os.stat(".git", dir_fd=self.repo_fd, follow_symlinks=False)
        except OSError as exc:
            os.close(self.repo_fd)
            raise VerificationError("DEDICATED_GIT_DIRECTORY_REQUIRED") from exc
        require(
            stat.S_ISDIR(initial.st_mode),
            "DEDICATED_GIT_DIRECTORY_LSTAT_REQUIRED",
        )
        flags = os.O_RDONLY | os.O_CLOEXEC | os.O_DIRECTORY
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        try:
            self.fd = os.open(".git", flags, dir_fd=self.repo_fd)
        except OSError as exc:
            os.close(self.repo_fd)
            raise VerificationError("STABLE_GIT_DIRECTORY_OPEN_FAILED") from exc
        opened = os.fstat(self.fd)
        self.identity = (opened.st_dev, opened.st_ino, stat.S_IFMT(opened.st_mode))
        self.snapshot_root: Path | None = None
        self.query_git_dir: Path | None = None
        self.query_git_dir_fd: int | None = None
        self.query_git_dir_identity: tuple[int, int, int] | None = None
        self.snapshot_identity: dict[
            str, tuple[int, int, int, int, int, int, int, str]
        ] | None = None
        self.query_control_roots: tuple[str, ...] | None = None
        self.snapshot_copy_receipt: dict[str, Any] | None = None
        self.snapshot_budget = SnapshotWorkBudget()
        self._query_lock = threading.RLock()
        self.canonical_ref_name: str | None = None
        self.canonical_ref_start: str | None = None
        try:
            self.assert_stable()
            self._create_snapshot()
        except Exception:
            os.close(self.fd)
            os.close(self.repo_fd)
            if self.query_git_dir_fd is not None:
                os.close(self.query_git_dir_fd)
            self._destroy_snapshot()
            raise

    def _live_ref_target(self, ref_name: str) -> str:
        """Resolve one closed remote-tracking ref from the retained live Git fd."""
        require(
            type(ref_name) is str
            and ref_name == "refs/remotes/origin/om-research-operations",
            "CANONICAL_OPERATIONS_REF_NAME_INVALID",
        )
        command = [
            GIT_EXECUTABLE,
            "--no-replace-objects",
            f"--git-dir=/proc/self/fd/{self.fd}",
            "show-ref", "--verify", "--hash", ref_name,
        ]
        result = subprocess.run(
            command,
            env=GIT_FIXED_ENV,
            pass_fds=(self.fd,),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=30,
            check=False,
        )
        require(
            result.returncode == 0 and len(result.stdout) <= 128,
            "CANONICAL_OPERATIONS_REF_UNAVAILABLE",
        )
        try:
            target = result.stdout.decode("ascii", "strict").strip()
        except UnicodeDecodeError as exc:
            raise VerificationError("CANONICAL_OPERATIONS_REF_ENCODING") from exc
        require(SHA1.fullmatch(target) is not None,
                "CANONICAL_OPERATIONS_REF_TARGET_INVALID")
        return target

    def bind_canonical_operations_ref(self, anchor: Mapping[str, Any]) -> None:
        """Bind live ref and immutable snapshot to the exact claimed anchor."""
        ref_name = anchor["canonical_ref"]
        target = self._live_ref_target(ref_name)
        require(target == anchor["commit"],
                "CANONICAL_OPERATIONS_REF_ANCHOR_MISMATCH")
        snapshot_target = run_git(
            self.repo, "show-ref", "--verify", "--hash", ref_name
        ).decode("ascii", "strict").strip()
        require(snapshot_target == target,
                "CANONICAL_OPERATIONS_REF_SNAPSHOT_MISMATCH")
        self.canonical_ref_name = ref_name
        self.canonical_ref_start = target

    def assert_canonical_operations_ref_unchanged(self) -> None:
        require(
            self.canonical_ref_name is not None
            and self.canonical_ref_start is not None,
            "CANONICAL_OPERATIONS_REF_BINDING_REQUIRED",
        )
        require(
            self._live_ref_target(self.canonical_ref_name)
            == self.canonical_ref_start,
            "CANONICAL_OPERATIONS_REF_MOVED_DURING_VERIFICATION",
        )

    def canonical_operations_ref_receipt(self) -> dict[str, str]:
        self.assert_canonical_operations_ref_unchanged()
        return {
            "ref": self.canonical_ref_name,
            "start": self.canonical_ref_start,
            "end": self.canonical_ref_start,
            "stability": "PASS_EXACT_START_END",
        }

    @staticmethod
    def _read_fd_bounded(fd: int, size: int, budget: SnapshotWorkBudget,
                         label: str) -> bytes:
        budget.check()
        chunks: list[bytes] = []
        observed = 0
        while observed < size:
            budget.check()
            chunk = os.read(fd, min(SNAPSHOT_COPY_CHUNK_BYTES, size - observed))
            budget.check()
            if not chunk:
                break
            observed += len(chunk)
            require(observed <= size, "GIT_SNAPSHOT_FILE_SIZE_CHANGED:" + label)
            chunks.append(chunk)
        budget.check()
        require(observed == size, "GIT_SNAPSHOT_FILE_SIZE_CHANGED:" + label)
        return b"".join(chunks)

    @classmethod
    def _closed_tree_identity(
        cls, root_fd: int, budget: SnapshotWorkBudget,
        *, selected_roots: tuple[str, ...] | None = None,
    ) -> dict[str, tuple[int, int, int, int, int, int, int, str]]:
        """Descriptor-relative identity; pathnames never select a source object."""
        identities: dict[str, tuple[int, int, int, int, int, int, int, str]] = {}
        pending: list[tuple[int, str, int]] = [(os.dup(root_fd), "", 0)]
        while pending:
            directory_fd, prefix, depth = pending.pop()
            budget.check()
            try:
                children = sorted(os.scandir(directory_fd), key=lambda item: item.name)
            except OSError as exc:
                os.close(directory_fd)
                raise VerificationError("GIT_SNAPSHOT_ENUMERATION_FAILED") from exc
            try:
              for child in children:
                budget.check()
                relative = f"{prefix}/{child.name}" if prefix else child.name
                if selected_roots is not None and not any(
                    relative == root or relative.startswith(root + "/")
                    or root.startswith(relative + "/") for root in selected_roots
                ):
                    continue
                try:
                    metadata = os.stat(
                        child.name, dir_fd=directory_fd, follow_symlinks=False
                    )
                except OSError as exc:
                    raise VerificationError("GIT_SNAPSHOT_ENTRY_UNREADABLE") from exc
                budget.observe_entry(
                    is_file=stat.S_ISREG(metadata.st_mode),
                    byte_count=metadata.st_size if stat.S_ISREG(metadata.st_mode) else 0,
                )
                require(not stat.S_ISLNK(metadata.st_mode),
                        "GIT_SNAPSHOT_SYMLINK_REJECTED:" + relative)
                if stat.S_ISDIR(metadata.st_mode):
                    require(depth < MAX_SNAPSHOT_DEPTH,
                            "GIT_SNAPSHOT_DEPTH_BUDGET_EXCEEDED")
                    flags = os.O_RDONLY | os.O_CLOEXEC | os.O_DIRECTORY
                    if hasattr(os, "O_NOFOLLOW"):
                        flags |= os.O_NOFOLLOW
                    child_fd = os.open(child.name, flags, dir_fd=directory_fd)
                    opened = os.fstat(child_fd)
                    require(
                        (opened.st_dev, opened.st_ino, stat.S_IFMT(opened.st_mode))
                        == (metadata.st_dev, metadata.st_ino, stat.S_IFMT(metadata.st_mode)),
                        "GIT_SNAPSHOT_DIRECTORY_IDENTITY_CHANGED:" + relative,
                    )
                    identities[relative + "/"] = (
                        stat.S_IFMT(metadata.st_mode), metadata.st_dev, metadata.st_ino,
                        metadata.st_nlink, metadata.st_mtime_ns, metadata.st_ctime_ns, 0, "",
                    )
                    pending.append((child_fd, relative, depth + 1))
                    continue
                require(stat.S_ISREG(metadata.st_mode),
                        "GIT_SNAPSHOT_NONREGULAR_REJECTED:" + relative)
                require(metadata.st_nlink == 1,
                        "GIT_SNAPSHOT_HARDLINK_REJECTED:" + relative)
                flags = os.O_RDONLY | os.O_CLOEXEC
                if hasattr(os, "O_NOFOLLOW"):
                    flags |= os.O_NOFOLLOW
                try:
                    file_fd = os.open(child.name, flags, dir_fd=directory_fd)
                except OSError as exc:
                    raise VerificationError("GIT_SNAPSHOT_FILE_UNREADABLE") from exc
                try:
                    opened = os.fstat(file_fd)
                    require(opened.st_nlink == 1,
                            "GIT_SNAPSHOT_HARDLINK_REJECTED:" + relative)
                    require(
                        (opened.st_dev, opened.st_ino, opened.st_size)
                        == (metadata.st_dev, metadata.st_ino, metadata.st_size),
                        "GIT_SNAPSHOT_FILE_IDENTITY_CHANGED:" + relative,
                    )
                    raw = cls._read_fd_bounded(
                        file_fd, opened.st_size, budget, relative
                    )
                    after = os.fstat(file_fd)
                    require(
                        (after.st_dev, after.st_ino, after.st_size, after.st_nlink,
                         after.st_mtime_ns, after.st_ctime_ns)
                        == (opened.st_dev, opened.st_ino, opened.st_size, opened.st_nlink,
                            opened.st_mtime_ns, opened.st_ctime_ns),
                        "GIT_SNAPSHOT_FILE_IDENTITY_CHANGED:" + relative,
                    )
                finally:
                    os.close(file_fd)
                identities[relative] = (
                    stat.S_IFMT(metadata.st_mode), metadata.st_dev, metadata.st_ino,
                    metadata.st_nlink, metadata.st_mtime_ns, metadata.st_ctime_ns,
                    len(raw), hashlib.sha256(raw).hexdigest(),
                )
            finally:
                os.close(directory_fd)
        return identities

    @classmethod
    def _bounded_snapshot_copy(
        cls, source_fd: int, destination: Path, budget: SnapshotWorkBudget
    ) -> dict[str, Any]:
        """Copy one ordinary metadata tree while enforcing every bound in flight."""
        entries = 0
        files = 0
        copied_bytes = 0
        max_depth_seen = 0
        destination.mkdir(mode=0o700)
        root_copy_fd = os.dup(source_fd)
        root_opened = os.fstat(root_copy_fd)
        pending: list[tuple[int, Path, str, int, tuple[int, ...]]] = [(
            root_copy_fd, destination, "", 0,
            (root_opened.st_dev, root_opened.st_ino, root_opened.st_nlink,
             root_opened.st_mtime_ns, root_opened.st_ctime_ns),
        )]
        while pending:
            source_dir_fd, destination_dir, prefix, depth, directory_identity = pending.pop()
            budget.check()
            require(depth <= MAX_SNAPSHOT_DEPTH, "GIT_SNAPSHOT_DEPTH_BUDGET_EXCEEDED")
            max_depth_seen = max(max_depth_seen, depth)
            try:
                children = sorted(os.scandir(source_dir_fd), key=lambda item: item.name)
            except OSError as exc:
                os.close(source_dir_fd)
                raise VerificationError("GIT_SNAPSHOT_ENUMERATION_FAILED") from exc
            try:
              for child in children:
                budget.check()
                relative = f"{prefix}/{child.name}" if prefix else child.name
                require(
                    len(relative.encode("utf-8")) <= MAX_SNAPSHOT_PATH_BYTES,
                    "GIT_SNAPSHOT_PATH_BUDGET_EXCEEDED",
                )
                entries += 1
                require(entries <= MAX_SNAPSHOT_ENTRIES,
                        "GIT_SNAPSHOT_ENTRY_BUDGET_EXCEEDED")
                destination_path = destination / relative
                try:
                    before = os.stat(
                        child.name, dir_fd=source_dir_fd, follow_symlinks=False
                    )
                except OSError as exc:
                    raise VerificationError("GIT_SNAPSHOT_ENTRY_UNREADABLE") from exc
                budget.observe_entry(
                    is_file=stat.S_ISREG(before.st_mode),
                    byte_count=before.st_size if stat.S_ISREG(before.st_mode) else 0,
                )
                require(not stat.S_ISLNK(before.st_mode),
                        "GIT_SNAPSHOT_SYMLINK_REJECTED:" + relative)
                if stat.S_ISDIR(before.st_mode):
                    require(depth < MAX_SNAPSHOT_DEPTH,
                            "GIT_SNAPSHOT_DEPTH_BUDGET_EXCEEDED")
                    destination_path.mkdir(mode=0o700)
                    flags = os.O_RDONLY | os.O_CLOEXEC | os.O_DIRECTORY
                    if hasattr(os, "O_NOFOLLOW"):
                        flags |= os.O_NOFOLLOW
                    child_fd = os.open(child.name, flags, dir_fd=source_dir_fd)
                    opened = os.fstat(child_fd)
                    require(
                        (opened.st_dev, opened.st_ino, stat.S_IFMT(opened.st_mode))
                        == (before.st_dev, before.st_ino, stat.S_IFMT(before.st_mode)),
                        "GIT_SNAPSHOT_DIRECTORY_IDENTITY_CHANGED:" + relative,
                    )
                    pending.append((
                        child_fd, destination_path, relative, depth + 1,
                        (opened.st_dev, opened.st_ino, opened.st_nlink,
                         opened.st_mtime_ns, opened.st_ctime_ns),
                    ))
                    continue
                require(stat.S_ISREG(before.st_mode),
                        "GIT_SNAPSHOT_NONREGULAR_REJECTED:" + relative)
                files += 1
                require(files <= MAX_SNAPSHOT_FILES,
                        "GIT_SNAPSHOT_FILE_BUDGET_EXCEEDED")
                require(before.st_size >= 0, "GIT_SNAPSHOT_FILE_SIZE_INVALID")
                require(before.st_nlink == 1,
                        "GIT_SNAPSHOT_SOURCE_HARDLINK_REJECTED:" + relative)
                require(copied_bytes + before.st_size <= MAX_SNAPSHOT_BYTES,
                        "GIT_SNAPSHOT_BYTE_BUDGET_EXCEEDED")
                flags = os.O_RDONLY | os.O_CLOEXEC
                if hasattr(os, "O_NOFOLLOW"):
                    flags |= os.O_NOFOLLOW
                try:
                    file_fd = os.open(child.name, flags, dir_fd=source_dir_fd)
                except OSError as exc:
                    raise VerificationError("GIT_SNAPSHOT_FILE_OPEN_FAILED") from exc
                read_bytes = 0
                try:
                    opened = os.fstat(file_fd)
                    require(
                        stat.S_ISREG(opened.st_mode)
                        and opened.st_nlink == 1
                        and (opened.st_dev, opened.st_ino, opened.st_size,
                             opened.st_mtime_ns, opened.st_ctime_ns)
                            == (before.st_dev, before.st_ino, before.st_size,
                                before.st_mtime_ns, before.st_ctime_ns),
                        "GIT_SNAPSHOT_FILE_IDENTITY_CHANGED:" + relative,
                    )
                    destination_fd = os.open(
                        destination_path,
                        os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_CLOEXEC,
                        0o600,
                    )
                    try:
                        while True:
                            budget.check()
                            chunk = os.read(file_fd, SNAPSHOT_COPY_CHUNK_BYTES)
                            budget.check()
                            if not chunk:
                                break
                            read_bytes += len(chunk)
                            require(read_bytes <= before.st_size,
                                    "GIT_SNAPSHOT_FILE_SIZE_CHANGED:" + relative)
                            offset = 0
                            while offset < len(chunk):
                                budget.check()
                                written = os.write(destination_fd, chunk[offset:])
                                budget.check()
                                require(written > 0, "GIT_SNAPSHOT_WRITE_FAILED")
                                offset += written
                    finally:
                        os.close(destination_fd)
                    after = os.fstat(file_fd)
                    require(
                        read_bytes == before.st_size
                        and (after.st_dev, after.st_ino, after.st_size, after.st_nlink,
                             after.st_mtime_ns, after.st_ctime_ns)
                            == (before.st_dev, before.st_ino, before.st_size,
                                before.st_nlink, before.st_mtime_ns, before.st_ctime_ns),
                        "GIT_SNAPSHOT_FILE_IDENTITY_CHANGED:" + relative,
                    )
                finally:
                    os.close(file_fd)
                copied = os.stat(destination_path, follow_symlinks=False)
                require(copied.st_nlink == 1,
                        "GIT_SNAPSHOT_DESTINATION_HARDLINK_REJECTED:" + relative)
                copied_bytes += read_bytes
            finally:
                after_directory = os.fstat(source_dir_fd)
                os.close(source_dir_fd)
            require(
                (after_directory.st_dev, after_directory.st_ino,
                 after_directory.st_nlink, after_directory.st_mtime_ns,
                 after_directory.st_ctime_ns) == directory_identity,
                "GIT_SNAPSHOT_DIRECTORY_IDENTITY_CHANGED:" + (prefix or "."),
            )
        budget.check()
        return {
            "entries": entries,
            "files": files,
            "bytes": copied_bytes,
            "max_depth": max_depth_seen,
            "limits": {
                "max_entries": MAX_SNAPSHOT_ENTRIES,
                "max_files": MAX_SNAPSHOT_FILES,
                "max_bytes": MAX_SNAPSHOT_BYTES,
                "max_depth": MAX_SNAPSHOT_DEPTH,
                "max_path_bytes": MAX_SNAPSHOT_PATH_BYTES,
                "max_seconds": MAX_SNAPSHOT_CONSTRUCTION_SECONDS,
                "wall_time_semantics": "EXCLUSIVE_ELAPSED_LT_MAX_SECONDS",
            },
            "shared_budget": budget.receipt(),
        }

    def _create_snapshot(self) -> None:
        self.snapshot_root = Path(tempfile.mkdtemp(
            prefix="project-om-git-snapshot-"
        ))
        self.query_git_dir = self.snapshot_root / "git"
        try:
            self.snapshot_copy_receipt = self._bounded_snapshot_copy(
                self.fd, self.query_git_dir, self.snapshot_budget
            )
        except OSError as exc:
            raise VerificationError("GIT_SNAPSHOT_COPY_FAILED") from exc
        flags = os.O_RDONLY | os.O_CLOEXEC | os.O_DIRECTORY
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        try:
            self.query_git_dir_fd = os.open(self.query_git_dir, flags)
        except OSError as exc:
            raise VerificationError("GIT_SNAPSHOT_ROOT_OPEN_FAILED") from exc
        opened = os.fstat(self.query_git_dir_fd)
        self.query_git_dir_identity = (
            opened.st_dev, opened.st_ino, stat.S_IFMT(opened.st_mode)
        )
        self._make_snapshot_read_only()
        self.snapshot_budget.begin_phase("identity_recheck")
        self.snapshot_identity = self._closed_tree_identity(
            self.query_git_dir_fd, self.snapshot_budget
        )
        self.query_control_roots = self._derive_query_control_roots()
        self.assert_stable()

    def _derive_query_control_roots(self) -> tuple[str, ...]:
        """Close each query over only metadata that can affect exact-object reads."""
        require(self.query_git_dir_fd is not None, "GIT_SNAPSHOT_REQUIRED")
        roots = {
            "HEAD", "config", "packed-refs", "refs/replace", "shallow",
            "commondir", "info/grafts", "objects/info",
        }
        flags = os.O_RDONLY | os.O_CLOEXEC
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        try:
            head_fd = os.open("HEAD", flags, dir_fd=self.query_git_dir_fd)
        except OSError as exc:
            raise VerificationError("GIT_SNAPSHOT_HEAD_UNREADABLE") from exc
        try:
            opened = os.fstat(head_fd)
            require(
                stat.S_ISREG(opened.st_mode)
                and opened.st_nlink == 1
                and 0 < opened.st_size <= MAX_SNAPSHOT_PATH_BYTES,
                "GIT_SNAPSHOT_HEAD_INVALID",
            )
            raw = self._read_fd_bounded(
                head_fd, opened.st_size, self.snapshot_budget, "HEAD"
            )
            after = os.fstat(head_fd)
            require(
                (after.st_dev, after.st_ino, after.st_size, after.st_nlink,
                 after.st_mtime_ns, after.st_ctime_ns)
                == (opened.st_dev, opened.st_ino, opened.st_size, opened.st_nlink,
                    opened.st_mtime_ns, opened.st_ctime_ns),
                "GIT_SNAPSHOT_FILE_IDENTITY_CHANGED:HEAD",
            )
        finally:
            os.close(head_fd)
        if raw.startswith(b"ref: "):
            try:
                target = raw[5:].strip().decode("ascii")
            except UnicodeDecodeError as exc:
                raise VerificationError("GIT_SNAPSHOT_HEAD_SYMBOLIC_REF_INVALID") from exc
            target_path = PurePosixPath(target)
            require(
                target.startswith("refs/")
                and not target_path.is_absolute()
                and ".." not in target_path.parts
                and "\\" not in target,
                "GIT_SNAPSHOT_HEAD_SYMBOLIC_REF_INVALID",
            )
            roots.add(target)
        return tuple(sorted(roots))

    def _make_snapshot_read_only(self) -> None:
        require(self.query_git_dir_fd is not None, "GIT_SNAPSHOT_REQUIRED")
        pending: list[tuple[int, str, int]] = [
            (os.dup(self.query_git_dir_fd), "", 0)
        ]
        directories: list[int] = []
        while pending:
            directory_fd, prefix, depth = pending.pop()
            self.snapshot_budget.check()
            require(depth <= MAX_SNAPSHOT_DEPTH,
                    "GIT_SNAPSHOT_DEPTH_BUDGET_EXCEEDED")
            directories.append(directory_fd)
            children = sorted(os.scandir(directory_fd), key=lambda item: item.name)
            self.snapshot_budget.check()
            for child in children:
                self.snapshot_budget.check()
                relative = f"{prefix}/{child.name}" if prefix else child.name
                require(
                    len(relative.encode("utf-8")) <= MAX_SNAPSHOT_PATH_BYTES,
                    "GIT_SNAPSHOT_PATH_BUDGET_EXCEEDED",
                )
                metadata = os.stat(
                    child.name, dir_fd=directory_fd, follow_symlinks=False
                )
                self.snapshot_budget.check()
                self.snapshot_budget.observe_entry(
                    is_file=stat.S_ISREG(metadata.st_mode),
                    byte_count=metadata.st_size if stat.S_ISREG(metadata.st_mode) else 0,
                )
                if stat.S_ISDIR(metadata.st_mode):
                    require(depth < MAX_SNAPSHOT_DEPTH,
                            "GIT_SNAPSHOT_DEPTH_BUDGET_EXCEEDED")
                    flags = os.O_RDONLY | os.O_CLOEXEC | os.O_DIRECTORY
                    if hasattr(os, "O_NOFOLLOW"):
                        flags |= os.O_NOFOLLOW
                    child_fd = os.open(child.name, flags, dir_fd=directory_fd)
                    self.snapshot_budget.check()
                    pending.append((child_fd, relative, depth + 1))
                elif stat.S_ISREG(metadata.st_mode):
                    require(metadata.st_nlink == 1,
                            "GIT_SNAPSHOT_DESTINATION_HARDLINK_REJECTED:" + relative)
                    os.chmod(
                        child.name, 0o400, dir_fd=directory_fd,
                        follow_symlinks=False,
                    )
                    self.snapshot_budget.check()
                else:
                    raise VerificationError("GIT_SNAPSHOT_NONREGULAR_REJECTED")
        for directory_fd in reversed(directories):
            self.snapshot_budget.check()
            os.fchmod(directory_fd, 0o500)
            self.snapshot_budget.check()
            os.close(directory_fd)

    def _destroy_snapshot(self) -> None:
        if self.snapshot_root is None or not self.snapshot_root.exists():
            return
        for root, directories, files in os.walk(self.snapshot_root, topdown=False):
            for name in files:
                try:
                    os.chmod(Path(root) / name, 0o600, follow_symlinks=False)
                except OSError:
                    pass
            for name in directories:
                try:
                    os.chmod(Path(root) / name, 0o700, follow_symlinks=False)
                except OSError:
                    pass
        try:
            os.chmod(self.snapshot_root, 0o700, follow_symlinks=False)
        except OSError:
            pass
        shutil.rmtree(self.snapshot_root)
        require(not self.snapshot_root.exists(), "GIT_SNAPSHOT_CLEANUP_FAILED")

    def assert_snapshot_root_stable(self) -> None:
        require(
            self.query_git_dir is not None
            and self.query_git_dir_fd is not None
            and self.query_git_dir_identity is not None,
            "GIT_SNAPSHOT_ROOT_REQUIRED",
        )
        try:
            current = os.lstat(self.query_git_dir)
            opened = os.fstat(self.query_git_dir_fd)
        except OSError as exc:
            raise VerificationError("GIT_SNAPSHOT_ROOT_IDENTITY_CHANGED") from exc
        current_identity = (
            current.st_dev, current.st_ino, stat.S_IFMT(current.st_mode)
        )
        opened_identity = (
            opened.st_dev, opened.st_ino, stat.S_IFMT(opened.st_mode)
        )
        require(
            stat.S_ISDIR(current.st_mode)
            and current_identity == self.query_git_dir_identity == opened_identity,
            "GIT_SNAPSHOT_ROOT_IDENTITY_CHANGED",
        )

    def assert_snapshot_unchanged(self) -> None:
        require(self.query_git_dir is not None and self.snapshot_identity is not None,
                "GIT_SNAPSHOT_REQUIRED")
        self.snapshot_budget.begin_phase("identity_recheck")
        require(
            self._closed_tree_identity(
                self.query_git_dir_fd, self.snapshot_budget
            ) == self.snapshot_identity,
            "GIT_SNAPSHOT_IDENTITY_CHANGED",
        )

    def _query_control_identity(self) -> dict[str, tuple[int, int, int, int, int, int, int, str]]:
        require(
            self.query_git_dir_fd is not None
            and self.query_control_roots is not None,
            "GIT_SNAPSHOT_REQUIRED",
        )
        return self._closed_tree_identity(
            self.query_git_dir_fd,
            self.snapshot_budget,
            selected_roots=self.query_control_roots,
        )

    @contextmanager
    def query_interval(self):
        with self._query_lock:
            self.snapshot_budget.begin_git_query_interval()
            self.assert_snapshot_root_stable()
            before = self._query_control_identity()
            self.snapshot_budget.observe_git_query()
            yield
            self.snapshot_budget.check()
            after = self._query_control_identity()
            require(before == after, "GIT_SNAPSHOT_QUERY_INTERVAL_MUTATION")
            self.assert_snapshot_root_stable()
            self.snapshot_budget.check()

    def assert_stable(self) -> None:
        try:
            current = os.stat(".git", dir_fd=self.repo_fd, follow_symlinks=False)
            opened = os.fstat(self.fd)
        except OSError as exc:
            raise VerificationError("GIT_DIRECTORY_IDENTITY_CHANGED") from exc
        require(
            stat.S_ISDIR(current.st_mode) and stat.S_ISDIR(opened.st_mode),
            "DEDICATED_GIT_DIRECTORY_LSTAT_REQUIRED",
        )
        current_identity = (
            current.st_dev, current.st_ino, stat.S_IFMT(current.st_mode)
        )
        opened_identity = (
            opened.st_dev, opened.st_ino, stat.S_IFMT(opened.st_mode)
        )
        require(
            current_identity == self.identity == opened_identity,
            "GIT_DIRECTORY_IDENTITY_CHANGED",
        )

    def close(self) -> None:
        try:
            self.assert_snapshot_unchanged()
        finally:
            if self.query_git_dir_fd is not None:
                os.close(self.query_git_dir_fd)
            os.close(self.fd)
            os.close(self.repo_fd)
            self._destroy_snapshot()


_ACTIVE_GIT_DIRECTORY: StableGitDirectory | None = None


@contextmanager
def stable_git_directory(repo: Path):
    """Bind all repository queries to one opened metadata-directory identity."""
    global _ACTIVE_GIT_DIRECTORY
    require(_ACTIVE_GIT_DIRECTORY is None, "NESTED_GIT_DIRECTORY_BINDING_REJECTED")
    binding = StableGitDirectory(repo)
    _ACTIVE_GIT_DIRECTORY = binding
    completed = False
    try:
        yield binding
        binding.assert_snapshot_unchanged()
        completed = True
    finally:
        _ACTIVE_GIT_DIRECTORY = None
        if completed:
            binding.close()
        else:
            try:
                if binding.query_git_dir_fd is not None:
                    os.close(binding.query_git_dir_fd)
                os.close(binding.fd)
                os.close(binding.repo_fd)
            finally:
                binding._destroy_snapshot()


class VerificationError(RuntimeError):
    """Structured fail-closed verification error."""


class AncestryTraversalBudget:
    """Closed, deterministic work limits for one complete-ancestry proof."""

    def __init__(
        self,
        *,
        max_nodes: int = MAX_ANCESTRY_NODES,
        max_edges: int = MAX_ANCESTRY_EDGES,
        max_git_queries: int = MAX_ANCESTRY_GIT_QUERIES,
        max_seconds: int = MAX_ANCESTRY_SECONDS,
    ) -> None:
        require(type(max_nodes) is int, "ANCESTRY_NODE_BUDGET_TYPE_INVALID")
        require(type(max_edges) is int, "ANCESTRY_EDGE_BUDGET_TYPE_INVALID")
        require(
            type(max_git_queries) is int,
            "ANCESTRY_GIT_QUERY_BUDGET_TYPE_INVALID",
        )
        require(type(max_seconds) is int, "ANCESTRY_WALL_TIME_BUDGET_TYPE_INVALID")
        require(
            1 <= max_nodes <= MAX_ANCESTRY_NODES,
            "ANCESTRY_NODE_BUDGET_OUT_OF_RANGE",
        )
        require(
            1 <= max_edges <= MAX_ANCESTRY_EDGES,
            "ANCESTRY_EDGE_BUDGET_OUT_OF_RANGE",
        )
        require(
            1 <= max_git_queries <= MAX_ANCESTRY_GIT_QUERIES,
            "ANCESTRY_GIT_QUERY_BUDGET_OUT_OF_RANGE",
        )
        require(
            1 <= max_seconds <= MAX_ANCESTRY_SECONDS,
            "ANCESTRY_WALL_TIME_BUDGET_OUT_OF_RANGE",
        )
        self.max_nodes = max_nodes
        self.max_edges = max_edges
        self.max_git_queries = max_git_queries
        self.max_seconds = max_seconds
        self.nodes = 0
        self.edges = 0
        self.git_queries = 0
        self.started = time.monotonic()

    def remaining_seconds(self) -> float:
        remaining = self.max_seconds - (time.monotonic() - self.started)
        require(remaining > 0, "ANCESTRY_WALL_TIME_BUDGET_EXCEEDED")
        return remaining

    def visit_node(self) -> None:
        self.remaining_seconds()
        require(self.nodes < self.max_nodes, "ANCESTRY_NODE_BUDGET_EXCEEDED")
        self.nodes += 1

    def add_edges(self, count: int) -> None:
        require(type(count) is int and count >= 0, "ANCESTRY_EDGE_COUNT_INVALID")
        self.remaining_seconds()
        require(
            self.edges + count <= self.max_edges,
            "ANCESTRY_EDGE_BUDGET_EXCEEDED",
        )
        self.edges += count

    def before_git_query(self) -> float:
        self.remaining_seconds()
        require(
            self.git_queries < self.max_git_queries,
            "ANCESTRY_GIT_QUERY_BUDGET_EXCEEDED",
        )
        self.git_queries += 1
        return min(30.0, self.remaining_seconds())

    def receipt(self) -> dict[str, Any]:
        self.remaining_seconds()
        return {
            "nodes": self.nodes,
            "edges": self.edges,
            "git_queries": self.git_queries,
            "limits": {
                "max_nodes": self.max_nodes,
                "max_edges": self.max_edges,
                "max_git_queries": self.max_git_queries,
                "max_seconds": self.max_seconds,
                "wall_time_semantics": "EXCLUSIVE_ELAPSED_LT_MAX_SECONDS",
            },
        }


def require(condition: bool, code: str) -> None:
    if not condition:
        raise VerificationError(code)


def strict_json(raw: bytes) -> Any:
    def pairs(values: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in values:
            if key in result:
                raise VerificationError("DUPLICATE_JSON_KEY:" + key)
            result[key] = value
        return result

    try:
        return json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=pairs,
            parse_constant=lambda value: (_ for _ in ()).throw(
                VerificationError("NONFINITE_JSON_NUMBER:" + value)
            ),
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise VerificationError("INVALID_JSON") from exc


def exact_keys(value: Any, expected: set[str], label: str) -> None:
    require(type(value) is dict, f"{label}:OBJECT_REQUIRED")
    actual = set(value)
    require(actual == expected, f"{label}:KEY_SET_MISMATCH:{sorted(actual ^ expected)}")


def canonical_value_sha256(value: Any) -> str:
    raw = json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def safe_path(value: Any, label: str) -> str:
    require(type(value) is str and value != "", f"{label}:PATH_REQUIRED")
    require(
        unicodedata.normalize("NFC", value) == value
        and all(not unicodedata.category(character).startswith("C") for character in value),
        f"{label}:NONCANONICAL_PATH",
    )
    path = PurePosixPath(value)
    require(not path.is_absolute(), f"{label}:ABSOLUTE_PATH")
    require(".." not in path.parts and "\\" not in value, f"{label}:UNSAFE_PATH")
    require(path.as_posix() == value, f"{label}:NONCANONICAL_PATH")
    return value


def run_git(
    repo: Path,
    *args: str,
    input_bytes: bytes | None = None,
    budget: AncestryTraversalBudget | None = None,
    max_output_bytes: int | None = None,
    max_input_bytes: int | None = None,
) -> bytes:
    binding = _ACTIVE_GIT_DIRECTORY
    if binding is not None:
        require(repo == binding.repo, "GIT_DIRECTORY_BINDING_REPOSITORY_MISMATCH")
        binding.assert_snapshot_root_stable()
    for name in os.environ:
        if any(
            name == prefix or (
                prefix.endswith("_") and name.startswith(prefix)
            )
            for prefix in GIT_OBJECT_GRAPH_ENV_PREFIXES
        ):
            raise VerificationError(f"GIT_OBJECT_GRAPH_ENVIRONMENT_OVERRIDE:{name}")
    require(
        Path(GIT_EXECUTABLE).is_file(),
        "PINNED_GIT_EXECUTABLE_UNAVAILABLE",
    )
    timeout = 30.0 if budget is None else budget.before_git_query()
    if binding is None:
        command = [GIT_EXECUTABLE, "--no-replace-objects", "-C", str(repo), *args]
        pass_fds: tuple[int, ...] = ()
    else:
        require(binding.query_git_dir_fd is not None, "GIT_SNAPSHOT_REQUIRED")
        command = [
            GIT_EXECUTABLE,
            "--no-replace-objects",
            f"--git-dir=/proc/self/fd/{binding.query_git_dir_fd}",
            f"--work-tree={repo}",
            *args,
        ]
        pass_fds = (binding.query_git_dir_fd,)
    if max_output_bytes is not None:
        require(type(max_output_bytes) is int and max_output_bytes >= 1,
                "GIT_OUTPUT_BUDGET_INVALID")
    if max_input_bytes is not None:
        require(type(max_input_bytes) is int and max_input_bytes >= 1,
                "GIT_INPUT_BUDGET_INVALID")
        require(input_bytes is not None, "BOUNDED_GIT_INPUT_REQUIRED")
        require(len(input_bytes) <= max_input_bytes,
                "GIT_INPUT_BYTE_BUDGET_EXCEEDED")
    try:
        context = binding.query_interval() if binding is not None else nullcontext()
        with context:
            if binding is not None:
                timeout = min(timeout, binding.snapshot_budget.remaining_seconds())
            if max_output_bytes is None:
                completed = subprocess.run(
                    command,
                    input=input_bytes, env=GIT_FIXED_ENV,
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
                    timeout=timeout, pass_fds=pass_fds,
                )
            else:
                process = subprocess.Popen(
                    command, env=GIT_FIXED_ENV,
                    stdin=(subprocess.PIPE if input_bytes is not None
                           else subprocess.DEVNULL),
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    pass_fds=pass_fds,
                )
                assert process.stdout is not None and process.stderr is not None
                os.set_blocking(process.stdout.fileno(), False)
                os.set_blocking(process.stderr.fileno(), False)
                output_parts: list[bytes] = []
                error_parts: list[bytes] = []
                output_size = 0
                error_size = 0
                deadline = time.monotonic() + timeout
                stdout_open = True
                stderr_open = True
                input_offset = 0
                stdin_open = input_bytes is not None
                if stdin_open:
                    assert process.stdin is not None
                    os.set_blocking(process.stdin.fileno(), False)
                try:
                    while (stdin_open or stdout_open or stderr_open
                           or process.poll() is None):
                        require(time.monotonic() < deadline,
                                "GIT_BOUNDED_OUTPUT_TIME_BUDGET_EXCEEDED")
                        progress = False
                        if stdin_open:
                            assert input_bytes is not None and process.stdin is not None
                            try:
                                written = os.write(
                                    process.stdin.fileno(),
                                    input_bytes[input_offset:input_offset
                                                + SNAPSHOT_COPY_CHUNK_BYTES],
                                )
                            except BlockingIOError:
                                written = 0
                            except BrokenPipeError:
                                stdin_open = False
                                process.stdin.close()
                            if written:
                                progress = True
                                input_offset += written
                            if stdin_open and input_offset == len(input_bytes):
                                process.stdin.close()
                                stdin_open = False
                        if stdout_open:
                            try:
                                chunk = os.read(
                                    process.stdout.fileno(),
                                    min(SNAPSHOT_COPY_CHUNK_BYTES,
                                        max_output_bytes - output_size + 1),
                                )
                            except BlockingIOError:
                                chunk = None
                            if chunk == b"":
                                stdout_open = False
                            elif chunk:
                                progress = True
                                output_size += len(chunk)
                                require(output_size <= max_output_bytes,
                                        "GIT_OUTPUT_BYTE_BUDGET_EXCEEDED")
                                output_parts.append(chunk)
                        if stderr_open:
                            try:
                                chunk = os.read(process.stderr.fileno(), 65536)
                            except BlockingIOError:
                                chunk = None
                            if chunk == b"":
                                stderr_open = False
                            elif chunk:
                                progress = True
                                error_size += len(chunk)
                                require(error_size <= 65536,
                                        "GIT_ERROR_OUTPUT_BUDGET_EXCEEDED")
                                error_parts.append(chunk)
                        if not progress:
                            time.sleep(0.001)
                    returncode = process.wait(timeout=max(0.001, deadline - time.monotonic()))
                except BaseException:
                    process.kill()
                    process.wait()
                    if process.stdin is not None and not process.stdin.closed:
                        process.stdin.close()
                    process.stdout.close()
                    process.stderr.close()
                    raise
                process.stdout.close()
                process.stderr.close()
                completed = subprocess.CompletedProcess(
                    command, returncode, b"".join(output_parts), b"".join(error_parts)
                )
    except subprocess.TimeoutExpired as exc:
        if binding is not None:
            raise VerificationError(
                "GIT_SNAPSHOT_PHASE_TIME_BUDGET_EXCEEDED:git_query_interval"
            ) from exc
        if budget is not None:
            raise VerificationError("ANCESTRY_WALL_TIME_BUDGET_EXCEEDED") from exc
        raise
    if budget is not None:
        budget.remaining_seconds()
    if completed.returncode != 0:
        detail = completed.stderr.decode("utf-8", "replace").strip()[:300]
        raise VerificationError(f"GIT_COMMAND_FAILED:{args[0]}:{detail}")
    return completed.stdout


def _legacy_prefix_baseline_digest(
    values: tuple[tuple[str, str, str, str, int], ...]
) -> str:
    payload = [
        {
            "mode": mode,
            "object_oid": object_oid,
            "object_type": object_type,
            "path": path,
            "size_bytes": size,
        }
        for path, mode, object_type, object_oid, size in values
    ]
    return hashlib.sha256(json.dumps(
        payload, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")).hexdigest()


def _checkpoint_container_baseline_digest(
    values: tuple[tuple[str, str, str, str, int], ...]
) -> str:
    payload = [
        {
            "mode": mode,
            "object_oid": object_oid,
            "object_type": object_type,
            "path": path,
        }
        for path, mode, object_type, object_oid, _ in values
    ]
    return hashlib.sha256(json.dumps(
        payload, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")).hexdigest()


def _classify_checkpoint_prefix_entries(
    values: tuple[tuple[str, str, str, str, int], ...]
) -> tuple[
    tuple[tuple[str, str, str, str, int], ...],
    tuple[tuple[str, str, str, str, int], ...],
    tuple[tuple[str, str, str, str, int], ...],
]:
    """Project direct entries using the one authoritative checkpoint grammar."""
    require(type(values) is tuple, "CHECKPOINT_INDEX_CLASSIFICATION_INPUT_INVALID")
    checkpoints: list[tuple[str, str, str, str, int]] = []
    legacy: list[tuple[str, str, str, str, int]] = []
    containers: list[tuple[str, str, str, str, int]] = []
    for value in values:
        require(
            type(value) is tuple and len(value) == 5,
            "CHECKPOINT_INDEX_CLASSIFICATION_ENTRY_INVALID",
        )
        path, mode, object_type, object_oid, size = value
        require(
            type(path) is str and path.startswith(CHECKPOINT_PREFIX)
            and type(mode) is str and type(object_type) is str
            and type(object_oid) is str and SHA1.fullmatch(object_oid) is not None
            and type(size) is int and size >= 0,
            "CHECKPOINT_INDEX_CLASSIFICATION_ENTRY_INVALID",
        )
        if object_type == "tree":
            containers.append(value)
        elif object_type == "blob" and CHECKPOINT_PATH.fullmatch(path) is not None:
            checkpoints.append(value)
        elif object_type == "blob":
            legacy.append(value)
        else:
            raise VerificationError("CHECKPOINT_INDEX_CLASSIFICATION_TYPE_INVALID")
    return tuple(sorted(checkpoints)), tuple(sorted(legacy)), tuple(sorted(containers))


def _validate_checkpoint_prefix_baselines(
    legacy: tuple[tuple[str, str, str, str, int], ...],
    containers: tuple[tuple[str, str, str, str, int], ...],
) -> None:
    require(
        len(legacy) == LEGACY_PREFIX_BASELINE_COUNT
        and sum(value[4] for value in legacy) == LEGACY_PREFIX_BASELINE_BYTES
        and _legacy_prefix_baseline_digest(legacy)
        == LEGACY_PREFIX_BASELINE_SHA256,
        "CHECKPOINT_INDEX_LEGACY_BASELINE_MISMATCH",
    )
    require(
        len(containers) == CHECKPOINT_CONTAINER_BASELINE_COUNT
        and _checkpoint_container_baseline_digest(containers)
        == CHECKPOINT_CONTAINER_BASELINE_SHA256,
        "CHECKPOINT_INDEX_CONTAINER_BASELINE_MISMATCH",
    )


class CheckpointPrefixIndex:
    """Verification-local immutable index of checkpoint-prefix tree entries."""

    def __init__(
        self,
        repo: Path,
        *,
        max_commits: int = MAX_CHECKPOINT_INDEX_COMMITS,
        max_entries: int = MAX_CHECKPOINT_INDEX_ENTRIES,
        max_paths: int = MAX_CHECKPOINT_INDEX_PATHS,
        max_path_bytes: int = MAX_CHECKPOINT_INDEX_PATH_BYTES,
        max_input_bytes: int = MAX_CHECKPOINT_INDEX_INPUT_BYTES,
        max_output_bytes: int = MAX_CHECKPOINT_INDEX_OUTPUT_BYTES,
        max_retained_bytes: int = MAX_CHECKPOINT_INDEX_RETAINED_BYTES,
        max_git_queries: int = MAX_CHECKPOINT_INDEX_GIT_QUERIES,
        max_depth: int = MAX_CHECKPOINT_INDEX_DEPTH,
        max_seconds: int = MAX_CHECKPOINT_INDEX_SECONDS,
    ) -> None:
        values = {
            "commits": (max_commits, MAX_CHECKPOINT_INDEX_COMMITS),
            "entries": (max_entries, MAX_CHECKPOINT_INDEX_ENTRIES),
            "paths": (max_paths, MAX_CHECKPOINT_INDEX_PATHS),
            "path_bytes": (max_path_bytes, MAX_CHECKPOINT_INDEX_PATH_BYTES),
            "input_bytes": (max_input_bytes, MAX_CHECKPOINT_INDEX_INPUT_BYTES),
            "output_bytes": (max_output_bytes, MAX_CHECKPOINT_INDEX_OUTPUT_BYTES),
            "retained_bytes": (
                max_retained_bytes, MAX_CHECKPOINT_INDEX_RETAINED_BYTES
            ),
            "git_queries": (max_git_queries, MAX_CHECKPOINT_INDEX_GIT_QUERIES),
            "depth": (max_depth, MAX_CHECKPOINT_INDEX_DEPTH),
            "seconds": (max_seconds, MAX_CHECKPOINT_INDEX_SECONDS),
        }
        for label, (value, maximum) in values.items():
            require(type(value) is int, "CHECKPOINT_INDEX_LIMIT_TYPE_INVALID:" + label)
            require(
                1 <= value <= maximum,
                "CHECKPOINT_INDEX_LIMIT_OUT_OF_RANGE:" + label,
            )
        require(
            max_retained_bytes >= max_output_bytes,
            "CHECKPOINT_INDEX_RETAINED_OUTPUT_LIMIT_INCOHERENT",
        )
        self.repo = repo
        self.max_commits = max_commits
        self.max_entries = max_entries
        self.max_paths = max_paths
        self.max_path_bytes = max_path_bytes
        self.max_input_bytes = max_input_bytes
        self.max_output_bytes = max_output_bytes
        self.max_retained_bytes = max_retained_bytes
        self.max_git_queries = max_git_queries
        self.max_depth = max_depth
        self.max_seconds = max_seconds
        self.started: float | None = None
        self.git_queries = 0
        self.input_bytes = 0
        self.output_bytes = 0
        self.retained_bytes = 0
        self.entries = 0
        self.paths = 0
        self.lookups = 0
        self._by_commit: dict[str, tuple[tuple[str, str, str, str, int], ...]] = {}
        self._prefix_tree_by_commit: dict[str, str | None] = {}
        self.legacy_baseline: tuple[tuple[str, str, str, str, int], ...] = ()
        self.container_baseline: tuple[tuple[str, str, str, str, int], ...] = ()
        self.edge_receipts: tuple[dict[str, Any], ...] = ()
        self.evolution_receipts: tuple[dict[str, Any], ...] = ()
        self.introduction_receipts: tuple[dict[str, Any], ...] = ()
        self.prefix_boundary_receipt: dict[str, Any] | None = None
        self.transition_count = 0
        self._primed = False
        self.ancestry_receipt: dict[str, Any] | None = None

    def _remaining_seconds(self) -> float:
        require(self.started is not None, "CHECKPOINT_INDEX_NOT_STARTED")
        remaining = self.max_seconds - (time.monotonic() - self.started)
        require(remaining > 0, "CHECKPOINT_INDEX_TIME_BUDGET_EXCEEDED")
        return remaining

    def _bounded_batch_query(self, args: tuple[str, ...], request: bytes) -> bytes:
        self._remaining_seconds()
        require(self.git_queries < self.max_git_queries,
                "CHECKPOINT_INDEX_GIT_QUERY_BUDGET_EXCEEDED")
        require(self.input_bytes + len(request) <= self.max_input_bytes,
                "CHECKPOINT_INDEX_INPUT_BYTE_BUDGET_EXCEEDED")
        require(self.output_bytes < self.max_output_bytes,
                "CHECKPOINT_INDEX_OUTPUT_BYTE_BUDGET_EXCEEDED")
        query_budget = AncestryTraversalBudget(
            max_nodes=1, max_edges=1, max_git_queries=1,
            max_seconds=max(1, int(self._remaining_seconds())),
        )
        raw = run_git(
            self.repo, *args, input_bytes=request, budget=query_budget,
            max_input_bytes=self.max_input_bytes - self.input_bytes,
            max_output_bytes=self.max_output_bytes - self.output_bytes,
        )
        self.git_queries += 1
        self.input_bytes += len(request)
        self.output_bytes += len(raw)
        require(self.output_bytes <= self.max_output_bytes,
                "CHECKPOINT_INDEX_OUTPUT_BYTE_BUDGET_EXCEEDED")
        self._remaining_seconds()
        return raw

    def _parse_tree(self, raw: bytes) -> list[tuple[str, str, str]]:
        parsed: list[tuple[str, str, str]] = []
        seen_names: set[str] = set()
        offset = 0
        while offset < len(raw):
            self._remaining_seconds()
            nul = raw.find(b"\0", offset)
            require(nul >= offset, "CHECKPOINT_INDEX_TREE_RECORD_TRUNCATED")
            header = raw[offset:nul]
            require(header.count(b" ") == 1,
                    "CHECKPOINT_INDEX_TREE_RECORD_MALFORMED")
            mode_raw, name_raw = header.split(b" ", 1)
            require(
                mode_raw in {b"100644", b"40000"},
                "CHECKPOINT_INDEX_MODE_CONFUSION",
            )
            require(nul + 21 <= len(raw), "CHECKPOINT_INDEX_TREE_OBJECT_TRUNCATED")
            object_oid = raw[nul + 1:nul + 21].hex()
            require(SHA1.fullmatch(object_oid) is not None,
                    "CHECKPOINT_INDEX_OBJECT_IDENTITY_INVALID")
            try:
                name = name_raw.decode("utf-8", "strict")
            except UnicodeError as exc:
                raise VerificationError("CHECKPOINT_INDEX_RECORD_ENCODING") from exc
            require(name != "" and "/" not in name and "\\" not in name,
                    "CHECKPOINT_INDEX_PATH_UNSAFE:" + name)
            require(all(unicodedata.category(char) not in {"Cc", "Cf"}
                        for char in name),
                    "CHECKPOINT_INDEX_PATH_CONTROL_CHARACTER:" + name)
            path = CHECKPOINT_PREFIX + name
            path_bytes = len(path.encode("utf-8"))
            require(1 <= path_bytes <= self.max_path_bytes,
                    "CHECKPOINT_INDEX_PATH_BYTE_BUDGET_EXCEEDED")
            require(PurePosixPath(path).as_posix() == path,
                    "CHECKPOINT_INDEX_PATH_NONCANONICAL:" + path)
            require(len(PurePosixPath(path).parts) <= self.max_depth,
                    "CHECKPOINT_INDEX_DEPTH_BUDGET_EXCEEDED")
            if CHECKPOINT_PATH.fullmatch(path) is not None:
                require(mode_raw == b"100644",
                        "CHECKPOINT_INDEX_CHECKPOINT_MODE_CONFUSION:" + path)
            if CHECKPOINT_CONTAINER_PATH.fullmatch(path) is not None:
                require(mode_raw == b"40000",
                        "CHECKPOINT_INDEX_CONTAINER_MODE_CONFUSION:" + path)
            require(name not in seen_names,
                    "CHECKPOINT_INDEX_DUPLICATE_OR_CONFLICTING_PATH:" + path)
            seen_names.add(name)
            parsed.append((
                path,
                "100644" if mode_raw == b"100644" else "040000",
                object_oid,
            ))
            offset = nul + 21
        require(offset == len(raw), "CHECKPOINT_INDEX_TREE_OBJECT_TRAILING_BYTES")
        return parsed

    def prime(
        self,
        commits: tuple[str, ...],
        parents_by_commit: Mapping[str, tuple[str, ...]],
        ancestry_receipt: dict[str, Any],
        *,
        root_tree_by_commit: Mapping[str, str] | None = None,
        prefix_boundary_claim: Mapping[str, Any] | None = None,
    ) -> None:
        require(not self._primed and not self._by_commit,
                "CHECKPOINT_INDEX_ALREADY_PRIMED")
        self.started = time.monotonic()
        require(type(commits) is tuple and len(commits) > 0,
                "CHECKPOINT_INDEX_COMMITS_REQUIRED")
        require(len(commits) == len(set(commits)) <= self.max_commits,
                "CHECKPOINT_INDEX_COMMIT_BUDGET_EXCEEDED")
        for commit in commits:
            require(type(commit) is str and SHA1.fullmatch(commit) is not None,
                    "CHECKPOINT_INDEX_COMMIT_INVALID")
            require(commit in parents_by_commit,
                    "CHECKPOINT_INDEX_PARENT_MAP_MISSING")
            require(all(parent in parents_by_commit
                        for parent in parents_by_commit[commit]),
                    "CHECKPOINT_INDEX_PARENT_OUTSIDE_COMPLETE_ANCESTRY")
        request = b"".join(
            (commit + ":" + CHECKPOINT_PREFIX.rstrip("/") + "\n").encode("ascii")
            for commit in commits
        )
        raw = self._bounded_batch_query(("cat-file", "--batch"), request)
        cursor = 0
        provisional: dict[str, list[tuple[str, str, str]]] = {}
        for commit in commits:
            self._remaining_seconds()
            expression = commit + ":" + CHECKPOINT_PREFIX.rstrip("/")
            newline = raw.find(b"\n", cursor)
            require(newline >= cursor, "CHECKPOINT_INDEX_BATCH_HEADER_TRUNCATED")
            header_raw = raw[cursor:newline]
            cursor = newline + 1
            missing = (expression + " missing").encode("ascii")
            if header_raw == missing:
                provisional[commit] = []
                self._prefix_tree_by_commit[commit] = None
                continue
            try:
                header = header_raw.decode("ascii", "strict").split(" ")
            except UnicodeError as exc:
                raise VerificationError("CHECKPOINT_INDEX_BATCH_HEADER_ENCODING") from exc
            require(len(header) == 3 and all(header),
                    "CHECKPOINT_INDEX_BATCH_HEADER_MALFORMED")
            tree, kind, size_raw = header
            require(SHA1.fullmatch(tree) is not None,
                    "CHECKPOINT_INDEX_TREE_IDENTITY_INVALID")
            require(kind == "tree", "CHECKPOINT_INDEX_PREFIX_OBJECT_NOT_TREE")
            self._prefix_tree_by_commit[commit] = tree
            require(size_raw.isascii() and size_raw.isdigit(),
                    "CHECKPOINT_INDEX_TREE_SIZE_INVALID")
            size = int(size_raw)
            require(cursor + size < len(raw),
                    "CHECKPOINT_INDEX_BATCH_CONTENT_TRUNCATED")
            tree_raw = raw[cursor:cursor + size]
            cursor += size
            require(raw[cursor:cursor + 1] == b"\n",
                    "CHECKPOINT_INDEX_BATCH_CONTENT_DELIMITER_MISSING")
            cursor += 1
            provisional[commit] = self._parse_tree(tree_raw)
        require(cursor == len(raw), "CHECKPOINT_INDEX_BATCH_TRAILING_OUTPUT")
        require(bool(provisional[commits[0]]),
                "CHECKPOINT_INDEX_EXPECTED_PREFIX_MISSING")

        if prefix_boundary_claim is not None:
            require(root_tree_by_commit is not None,
                    "CHECKPOINT_INDEX_BOUNDARY_ROOT_MAP_REQUIRED")
            exact_keys(prefix_boundary_claim, CHECKPOINT_PREFIX_BOUNDARY_KEYS,
                       "CHECKPOINT_PREFIX_BOUNDARY")
            require(dict(prefix_boundary_claim) == CHECKPOINT_PREFIX_BOUNDARY,
                    "CHECKPOINT_INDEX_BOUNDARY_CLAIM_MUTATION")
            boundary = CHECKPOINT_PREFIX_BOUNDARY
            parent = boundary["parent_commit"]
            child = boundary["child_commit"]
            require(parent in parents_by_commit and child in parents_by_commit,
                    "CHECKPOINT_INDEX_BOUNDARY_OUTSIDE_ANCESTRY")
            require(parents_by_commit[child][:1] == (parent,),
                    "CHECKPOINT_INDEX_BOUNDARY_PARENT_EDGE_MISMATCH")
            require(root_tree_by_commit.get(parent) == boundary["parent_root_tree"],
                    "CHECKPOINT_INDEX_BOUNDARY_PARENT_ROOT_MISMATCH")
            require(root_tree_by_commit.get(child) == boundary["child_root_tree"],
                    "CHECKPOINT_INDEX_BOUNDARY_CHILD_ROOT_MISMATCH")
            require(self._prefix_tree_by_commit[parent] is None,
                    "CHECKPOINT_INDEX_BOUNDARY_PARENT_PREFIX_PRESENT")
            require(
                self._prefix_tree_by_commit[child] == boundary["child_prefix_tree"],
                "CHECKPOINT_INDEX_BOUNDARY_CHILD_PREFIX_MISMATCH",
            )

        objects = tuple(sorted({object_oid for values in provisional.values()
                                for _, _, object_oid in values}))
        require(bool(objects), "CHECKPOINT_INDEX_OBJECTS_REQUIRED")
        object_request = b"".join(
            (object_oid + "\n").encode("ascii") for object_oid in objects
        )
        object_raw = self._bounded_batch_query(
            ("cat-file", "--batch-check"), object_request
        )
        object_lines = object_raw.splitlines()
        require(len(object_lines) == len(objects),
                "CHECKPOINT_INDEX_OBJECT_BATCH_CARDINALITY")
        object_metadata: dict[str, tuple[str, int]] = {}
        for expected, line in zip(objects, object_lines, strict=True):
            self._remaining_seconds()
            try:
                fields = line.decode("ascii", "strict").split(" ")
            except UnicodeError as exc:
                raise VerificationError("CHECKPOINT_INDEX_OBJECT_BATCH_ENCODING") from exc
            require(len(fields) == 3 and all(fields),
                    "CHECKPOINT_INDEX_OBJECT_BATCH_MALFORMED")
            object_oid, kind, size_raw = fields
            require(object_oid == expected,
                    "CHECKPOINT_INDEX_OBJECT_BATCH_REORDERED")
            require(kind in {"blob", "tree"},
                    "CHECKPOINT_INDEX_OBJECT_TYPE_CONFUSION")
            require(size_raw.isascii() and size_raw.isdigit(),
                    "CHECKPOINT_INDEX_SIZE_INVALID")
            object_metadata[object_oid] = (kind, int(size_raw))

        anchor_values: list[tuple[str, str, str, str, int]] = []
        for path, mode, object_oid in provisional[commits[0]]:
            kind, size = object_metadata[object_oid]
            expected_kind = "blob" if mode == "100644" else "tree"
            require(kind == expected_kind,
                    "CHECKPOINT_INDEX_OBJECT_TYPE_CONFUSION:" + path)
            anchor_values.append((path, mode, kind, object_oid, size))
        (anchor_checkpoints, self.legacy_baseline,
         self.container_baseline) = _classify_checkpoint_prefix_entries(
            tuple(anchor_values)
        )
        _validate_checkpoint_prefix_baselines(
            self.legacy_baseline, self.container_baseline
        )
        legacy_by_path = {value[0]: value for value in self.legacy_baseline}
        container_by_path = {value[0]: value for value in self.container_baseline}
        checkpoint_by_path = {value[0]: value for value in anchor_checkpoints}

        for commit in commits:
            entries: list[tuple[str, str, str, str, int]] = []
            for path, mode, object_oid in provisional[commit]:
                kind, size = object_metadata[object_oid]
                expected_kind = "blob" if mode == "100644" else "tree"
                require(kind == expected_kind,
                        "CHECKPOINT_INDEX_OBJECT_TYPE_CONFUSION:" + path)
                value = (path, mode, kind, object_oid, size)
                if kind == "tree":
                    require(CHECKPOINT_CONTAINER_PATH.fullmatch(path) is not None,
                            "CHECKPOINT_INDEX_UNDECLARED_CONTAINER:" + path)
                    expected = container_by_path.get(path)
                    require(
                        expected is not None,
                        "CHECKPOINT_INDEX_UNDECLARED_CONTAINER:" + path,
                    )
                    require(
                        value[:3] == expected[:3],
                        "CHECKPOINT_INDEX_CONTAINER_SCHEMA_MISMATCH:" + path,
                    )
                elif CHECKPOINT_PATH.fullmatch(path) is not None:
                    expected = checkpoint_by_path.get(path)
                    require(
                        expected is not None,
                        "CHECKPOINT_INDEX_UNDECLARED_CHECKPOINT:" + path,
                    )
                    require(
                        value[:3] == expected[:3],
                        "CHECKPOINT_INDEX_CHECKPOINT_SCHEMA_MISMATCH:" + path,
                    )
                else:
                    require(CHECKPOINT_CONTAINER_PATH.fullmatch(path) is None,
                            "CHECKPOINT_INDEX_CONTAINER_MODE_CONFUSION:" + path)
                    expected = legacy_by_path.get(path)
                    require(
                        expected is not None,
                        "CHECKPOINT_INDEX_UNDECLARED_LEGACY_ENTRY:" + path,
                    )
                    require(
                        value[:3] == expected[:3],
                        "CHECKPOINT_INDEX_LEGACY_SCHEMA_MISMATCH:" + path,
                    )
                retained = len(path.encode("utf-8")) + 100
                self.entries += 1
                self.paths += 1
                self.retained_bytes += retained
                require(self.entries <= self.max_entries,
                        "CHECKPOINT_INDEX_ENTRY_BUDGET_EXCEEDED")
                require(self.paths <= self.max_paths,
                        "CHECKPOINT_INDEX_PATH_BUDGET_EXCEEDED")
                require(self.retained_bytes <= self.max_retained_bytes,
                        "CHECKPOINT_INDEX_RETAINED_BYTE_BUDGET_EXCEEDED")
                entries.append(value)
            self._by_commit[commit] = tuple(sorted(entries))

        require(
            tuple(
                value for value in self._by_commit[commits[0]]
                if value[2] == "blob" and CHECKPOINT_PATH.fullmatch(value[0]) is not None
            ) == anchor_checkpoints,
            "CHECKPOINT_INDEX_CLASSIFICATION_PARITY_MISMATCH",
        )

        edge_receipts: list[dict[str, Any]] = []
        evolution_receipts: list[dict[str, Any]] = []
        introduction_receipts: list[dict[str, Any]] = []
        introductions_by_path: dict[str, int] = {}
        canonical_first_parent: list[str] = []
        canonical_cursor: str | None = commits[0]
        while canonical_cursor is not None:
            canonical_first_parent.append(canonical_cursor)
            canonical_parents = parents_by_commit[canonical_cursor]
            canonical_cursor = canonical_parents[0] if canonical_parents else None
        require(
            len(canonical_first_parent) <= len(commits),
            "CHECKPOINT_INDEX_FIRST_PARENT_LINEAGE_INVALID",
        )
        prefix_introduction_count = 0
        for commit in canonical_first_parent:
            current = {value[0]: value for value in self._by_commit[commit]}
            child_prefix_tree = self._prefix_tree_by_commit[commit]
            for parent_index, parent in enumerate(parents_by_commit[commit][:1]):
                previous = {value[0]: value for value in self._by_commit[parent]}
                parent_prefix_tree = self._prefix_tree_by_commit[parent]
                if child_prefix_tree is None:
                    require(parent_prefix_tree is None,
                            "CHECKPOINT_INDEX_PREFIX_REMOVAL:" + commit)
                    edge_receipts.append({
                        "child_commit": commit,
                        "child_prefix_tree": None,
                        "event_counts": {
                            "INTRODUCED": 0, "UNCHANGED": 0, "EVOLVED": 0,
                        },
                        "parent_commit": parent,
                        "parent_index": parent_index,
                        "parent_prefix_tree": None,
                        "path_count": 0,
                        "prefix_event": "ABSENT_UNCHANGED",
                        "sha256": hashlib.sha256(b"[]").hexdigest(),
                    })
                    continue
                if parent_prefix_tree is None:
                    prefix_introduction_count += 1
                    require(prefix_introduction_count == 1,
                            "CHECKPOINT_INDEX_PREFIX_REINTRODUCTION:" + commit)
                    require(prefix_boundary_claim is not None,
                            "CHECKPOINT_INDEX_UNBOUND_PREFIX_INTRODUCTION:" + commit)
                    boundary = CHECKPOINT_PREFIX_BOUNDARY
                    require(
                        commit == boundary["child_commit"]
                        and parent == boundary["parent_commit"]
                        and child_prefix_tree == boundary["child_prefix_tree"],
                        "CHECKPOINT_INDEX_PREFIX_INTRODUCTION_EDGE_MISMATCH",
                    )
                    self.prefix_boundary_receipt = {
                        **boundary,
                        "event": "PREFIX_INTRODUCED",
                        "parent_index": parent_index,
                    }
                removed = sorted(set(previous) - set(current))
                require(not removed,
                        "CHECKPOINT_INDEX_UNEXPECTED_REMOVAL:" + ",".join(removed))
                leaves: list[dict[str, Any]] = []
                event_counts = {"INTRODUCED": 0, "UNCHANGED": 0, "EVOLVED": 0}
                for path in sorted(set(current) | set(previous)):
                    before = previous.get(path)
                    after = current.get(path)
                    require(after is not None,
                            "CHECKPOINT_INDEX_UNEXPECTED_REMOVAL:" + path)
                    category = (
                        "CHECKPOINT" if CHECKPOINT_PATH.fullmatch(path) is not None
                        else "CONTAINER" if after[2] == "tree"
                        else "LEGACY"
                    )
                    if before is None:
                        event = "INTRODUCED"
                        introductions_by_path[path] = introductions_by_path.get(path, 0) + 1
                        require(introductions_by_path[path] == 1,
                                "CHECKPOINT_INDEX_REINTRODUCTION:" + path)
                    elif before == after:
                        event = "UNCHANGED"
                    else:
                        require(category != "CHECKPOINT",
                                "CHECKPOINT_INDEX_UNEXPECTED_MUTATION:" + path)
                        require(before[:3] == after[:3],
                                "CHECKPOINT_INDEX_EVOLUTION_SCHEMA_MISMATCH:" + path)
                        event = "EVOLVED"
                    leaf = {
                        "after": None if after is None else list(after),
                        "before": None if before is None else list(before),
                        "category": category,
                        "child_commit": commit,
                        "child_prefix_tree": child_prefix_tree,
                        "event": event,
                        "parent_commit": parent,
                        "parent_index": parent_index,
                        "parent_prefix_tree": parent_prefix_tree,
                        "path": path,
                    }
                    event_counts[event] += 1
                    self.transition_count += 1
                    require(self.transition_count <= self.max_entries,
                            "CHECKPOINT_INDEX_TRANSITION_BUDGET_EXCEEDED")
                    leaves.append(leaf)
                    if event == "EVOLVED":
                        evolution_receipts.append(dict(leaf))
                    elif event == "INTRODUCED":
                        introduction_receipts.append(dict(leaf))
                edge_receipts.append({
                    "child_commit": commit,
                    "child_prefix_tree": child_prefix_tree,
                    "event_counts": event_counts,
                    "parent_commit": parent,
                    "parent_index": parent_index,
                    "parent_prefix_tree": parent_prefix_tree,
                    "path_count": len(leaves),
                    "prefix_event": (
                        "PREFIX_INTRODUCED"
                        if parent_prefix_tree is None else "PREFIX_PRESENT"
                    ),
                    "sha256": hashlib.sha256(json.dumps(
                        leaves, sort_keys=True, separators=(",", ":")
                    ).encode("utf-8")).hexdigest(),
                })
        if prefix_boundary_claim is not None:
            require(prefix_introduction_count == 1,
                    "CHECKPOINT_INDEX_PREFIX_INTRODUCTION_COUNT_MISMATCH")
            require(self.prefix_boundary_receipt is not None,
                    "CHECKPOINT_INDEX_PREFIX_BOUNDARY_RECEIPT_MISSING")
        self.edge_receipts = tuple(edge_receipts)
        self.evolution_receipts = tuple(evolution_receipts)
        self.introduction_receipts = tuple(introduction_receipts)
        self.ancestry_receipt = dict(ancestry_receipt)
        self._primed = True
        self._remaining_seconds()

    def _load(self, commit: str) -> tuple[tuple[str, str, str, str, int], ...]:
        require(type(commit) is str and SHA1.fullmatch(commit) is not None,
                "CHECKPOINT_INDEX_COMMIT_INVALID")
        require(self._primed, "CHECKPOINT_INDEX_NOT_PRIMED")
        require(commit in self._by_commit,
                "CHECKPOINT_INDEX_WRONG_COMMIT_REUSE:" + commit)
        return self._by_commit[commit]

    def entries_for_commit(self, commit: str) -> tuple[dict[str, Any], ...]:
        self.lookups += 1
        return tuple(
            {
                "path": path,
                "mode": mode,
                "object_type": kind,
                "object_oid": object_oid,
                "blob": object_oid if kind == "blob" else None,
                "size": size,
            }
            for path, mode, kind, object_oid, size in self._load(commit)
        )

    def checkpoint_entries_for_commit(
        self, commit: str
    ) -> tuple[dict[str, Any], ...]:
        return tuple(
            entry for entry in self.entries_for_commit(commit)
            if CHECKPOINT_PATH.fullmatch(entry["path"]) is not None
        )

    def entry(self, commit: str, path: str) -> dict[str, Any] | None:
        require(type(path) is str and path.startswith(CHECKPOINT_PREFIX),
                "CHECKPOINT_INDEX_LOOKUP_PREFIX_REQUIRED")
        matches = [entry for entry in self.entries_for_commit(commit)
                   if entry["path"] == path]
        require(len(matches) <= 1, "CHECKPOINT_INDEX_LOOKUP_AMBIGUOUS")
        return None if not matches else dict(matches[0])

    def receipt(self) -> dict[str, Any]:
        require(self._primed and self.ancestry_receipt is not None,
                "CHECKPOINT_INDEX_NOT_PRIMED")
        self._remaining_seconds()
        canonical = [
            [commit, [list(value) for value in self._by_commit[commit]]]
            for commit in sorted(self._by_commit)
        ]
        digest = hashlib.sha256(json.dumps(
            canonical, ensure_ascii=False, separators=(",", ":")
        ).encode("utf-8")).hexdigest()
        return {
            "commit_count": len(self._by_commit),
            "entry_count": self.entries,
            "path_count": self.paths,
            "output_bytes": self.output_bytes,
            "input_bytes": self.input_bytes,
            "retained_bytes": self.retained_bytes,
            "git_queries": self.git_queries,
            "lookups": self.lookups,
            "sha256": digest,
            "transition_history": {
                "edge_count": len(self.edge_receipts),
                "path_transition_count": self.transition_count,
                "edge_receipts": [dict(value) for value in self.edge_receipts],
                "evolution_count": len(self.evolution_receipts),
                "evolutions": [dict(value) for value in self.evolution_receipts],
                "introduction_count": len(self.introduction_receipts),
                "introductions": [dict(value) for value in self.introduction_receipts],
                "sha256": hashlib.sha256(json.dumps({
                    "edges": self.edge_receipts,
                    "evolutions": self.evolution_receipts,
                    "introductions": self.introduction_receipts,
                }, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest(),
                "authority": "NONE",
                "graph": "EXACT_COMMIT_BOUND_FIRST_PARENT_EVENTS",
            },
            "checkpoint_prefix_introduction_boundary": (
                None if self.prefix_boundary_receipt is None
                else dict(self.prefix_boundary_receipt)
            ),
            "legacy_baseline": {
                "entries": [list(value) for value in self.legacy_baseline],
                "entry_count": len(self.legacy_baseline),
                "total_bytes": sum(value[4] for value in self.legacy_baseline),
                "sha256": _legacy_prefix_baseline_digest(self.legacy_baseline),
                "classification": "EXCLUDED_FROM_SEMANTIC_CHECKPOINT_LEDGER",
                "authority": "NONE",
            },
            "container_baseline": {
                "entries": [list(value) for value in self.container_baseline],
                "entry_count": len(self.container_baseline),
                "sha256": _checkpoint_container_baseline_digest(
                    self.container_baseline
                ),
                "classification": (
                    "TRANSITIVELY_BINDS_DESCENDANTS_"
                    "EXCLUDED_FROM_SEMANTIC_CHECKPOINT_LEDGER"
                ),
                "authority": "NONE",
            },
            "complete_ancestry": self.ancestry_receipt,
            "limits": {
                "max_commits": self.max_commits,
                "max_entries": self.max_entries,
                "max_paths": self.max_paths,
                "max_path_bytes": self.max_path_bytes,
                "max_input_bytes": self.max_input_bytes,
                "max_output_bytes": self.max_output_bytes,
                "max_retained_bytes": self.max_retained_bytes,
                "max_git_queries": self.max_git_queries,
                "max_depth": self.max_depth,
                "max_seconds": self.max_seconds,
                "time_semantics": "EXCLUSIVE_ELAPSED_LT_MAX_SECONDS",
            },
        }


def validate_git_object_graph_controls(repo: Path) -> dict[str, Any]:
    """Fail closed on metadata that can redirect or truncate object resolution."""
    if _ACTIVE_GIT_DIRECTORY is None:
        with stable_git_directory(repo):
            return validate_git_object_graph_controls(repo)
    binding = _ACTIVE_GIT_DIRECTORY
    require(binding is not None, "STABLE_GIT_DIRECTORY_BINDING_REQUIRED")
    binding.assert_snapshot_unchanged()
    object_format = run_git(repo, "rev-parse", "--show-object-format").decode(
        "ascii", "strict"
    ).strip()
    require(object_format == "sha1", f"UNSUPPORTED_GIT_OBJECT_FORMAT:{object_format}")
    shallow = run_git(repo, "rev-parse", "--is-shallow-repository").decode(
        "ascii", "strict"
    ).strip()
    require(shallow == "false", "SHALLOW_GIT_HISTORY_REJECTED")
    replacement_refs = run_git(
        repo, "for-each-ref", "--format=%(refname)", "refs/replace"
    ).decode("utf-8", "strict").splitlines()
    require(not replacement_refs, "GIT_REPLACEMENT_REFS_REJECTED")

    require(binding.query_git_dir is not None, "GIT_SNAPSHOT_REQUIRED")
    reported_git_dir = run_git(repo, "rev-parse", "--absolute-git-dir").decode(
        "utf-8", "strict"
    ).strip()
    require(
        reported_git_dir in {
            str(binding.query_git_dir),
            f"/proc/self/fd/{binding.query_git_dir_fd}",
        },
        "GIT_SNAPSHOT_NOT_USED",
    )
    git_dir = binding.query_git_dir
    common_raw = run_git(repo, "rev-parse", "--git-common-dir").decode(
        "utf-8", "strict"
    ).strip()
    require(
        common_raw in {
            str(binding.query_git_dir),
            f"/proc/self/fd/{binding.query_git_dir_fd}",
        },
        "SEPARATE_GIT_COMMON_DIRECTORY_REJECTED",
    )
    common_dir = binding.query_git_dir

    forbidden_metadata_absence: dict[str, str] = {}
    for relative in FORBIDDEN_RESOLUTION_METADATA:
        try:
            metadata = os.stat(
                relative, dir_fd=binding.query_git_dir_fd, follow_symlinks=False
            )
        except FileNotFoundError:
            metadata = None
        except OSError as exc:
            raise VerificationError(
                "GIT_OBJECT_GRAPH_METADATA_UNREADABLE:" + relative
            ) from exc
        if metadata is not None and (
            not stat.S_ISREG(metadata.st_mode) or metadata.st_size > 0
        ):
            raise VerificationError(
                "GIT_OBJECT_GRAPH_METADATA_REJECTED:" + relative
            )
        forbidden_metadata_absence[relative] = "ABSENT_OR_EMPTY_IN_QUERY_SNAPSHOT"

    local_names = run_git(
        repo, "config", "--local", "--name-only", "--null", "--list"
    ).decode("utf-8", "strict").split("\0")
    dangerous = []
    for name in filter(None, local_names):
        normalized = name.lower()
        if (
            normalized.startswith("include.")
            or normalized.startswith("includeif.")
            or normalized.startswith("extensions.")
            or normalized in {"core.alternaterefscommand", "core.alternaterefsprefix"}
            or (normalized.startswith("remote.") and (
                normalized.endswith(".promisor")
                or normalized.endswith(".partialclonefilter")
            ))
        ):
            dangerous.append(name)
    require(not dangerous, "GIT_OBJECT_GRAPH_LOCAL_CONFIG_REJECTED:" + ",".join(dangerous))
    return {
        "executable": GIT_EXECUTABLE,
        "object_format": object_format,
        "replacement_processing": "DISABLED_AND_REPLACEMENT_REFS_ABSENT",
        "history": "COMPLETE_NON_SHALLOW",
        "grafts": "ABSENT",
        "alternate_object_stores": "ABSENT",
        "environment": "CLOSED_FIXED_ENVIRONMENT",
        "git_common_directory": (
            "PRIVATE_CLOSED_SNAPSHOT_FROM_STABLE_OPENED_DIRECT_CHILD_DIRECTORY"
        ),
        "git_directory_identity": {
            "device": binding.identity[0],
            "inode": binding.identity[1],
            "mode_type": binding.identity[2],
            "query_transport": "PRIVATE_BOUNDED_METADATA_SNAPSHOT",
            "snapshot_entry_count": len(binding.snapshot_identity or {}),
            "snapshot_copy": binding.snapshot_copy_receipt,
            "forbidden_resolution_metadata": forbidden_metadata_absence,
        },
    }


def object_type(
    repo: Path, identity: str, *, budget: AncestryTraversalBudget | None = None
) -> str:
    require(type(identity) is str and SHA1.fullmatch(identity) is not None, "INVALID_OBJECT_ID")
    return run_git(repo, "cat-file", "-t", identity, budget=budget).decode("ascii").strip()


def commit_identity(
    repo: Path,
    commit: str,
    *,
    budget: AncestryTraversalBudget | None = None,
    cache: dict[str, tuple[str, tuple[str, ...]]] | None = None,
) -> tuple[str, list[str]]:
    require(type(commit) is str and SHA1.fullmatch(commit) is not None,
            "INVALID_OBJECT_ID")
    if cache is not None and commit in cache:
        cached_tree, cached_parents = cache[commit]
        return cached_tree, list(cached_parents)
    require(
        object_type(repo, commit, budget=budget) == "commit",
        f"COMMIT_OBJECT_REQUIRED:{commit}",
    )
    lines = run_git(repo, "cat-file", "-p", commit, budget=budget).decode(
        "utf-8", "strict"
    ).splitlines()
    require(lines and lines[0].startswith("tree "), f"COMMIT_TREE_MISSING:{commit}")
    tree = lines[0][5:]
    parents: list[str] = []
    for line in lines[1:]:
        if line.startswith("parent "):
            parents.append(line[7:])
        elif line == "":
            break
    require(
        object_type(repo, tree, budget=budget) == "tree",
        f"TREE_OBJECT_REQUIRED:{tree}",
    )
    if cache is not None:
        cache[commit] = (tree, tuple(parents))
    return tree, parents


def recursive_tree(repo: Path, commit: str) -> list[dict[str, Any]]:
    raw = run_git(repo, "ls-tree", "-r", "-l", "-z", commit)
    entries: list[dict[str, Any]] = []
    for record in raw.split(b"\0"):
        if not record:
            continue
        try:
            header, path_raw = record.split(b"\t", 1)
            mode, kind, blob, size_raw = header.decode("ascii").split()
            path = path_raw.decode("utf-8", "strict")
        except (ValueError, UnicodeDecodeError) as exc:
            raise VerificationError("INVALID_LS_TREE_RECORD") from exc
        require(kind == "blob", f"NON_BLOB_RECURSIVE_ENTRY:{path}:{kind}")
        require(SHA1.fullmatch(blob) is not None, f"INVALID_TREE_BLOB:{path}")
        require(size_raw.isdigit(), f"INVALID_TREE_SIZE:{path}")
        entries.append({"path": path, "mode": mode, "blob": blob, "size": int(size_raw)})
    entries.sort(key=lambda item: item["path"])
    require(len({item["path"] for item in entries}) == len(entries), "DUPLICATE_TREE_PATH")
    return entries


def git_blob(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def candidate_entry(
    repo: Path,
    candidate: str,
    path: str,
    *,
    cache: dict[tuple[str, str], dict[str, Any] | None] | None = None,
) -> dict[str, Any]:
    actual = tree_path_entry(repo, candidate, path, cache=cache)
    require(actual is not None, f"CANDIDATE_PATH_MISSING_OR_AMBIGUOUS:{path}")
    return actual


def tree_path_entry(
    repo: Path,
    candidate: str,
    path: str,
    *,
    budget: AncestryTraversalBudget | None = None,
    cache: dict[tuple[str, str], dict[str, Any] | None] | None = None,
) -> dict[str, Any] | None:
    key = (candidate, path)
    if cache is not None and key in cache:
        cached = cache[key]
        return None if cached is None else dict(cached)
    raw = run_git(repo, "ls-tree", "-l", candidate, "--", path, budget=budget)
    require(raw.count(b"\n") <= 1, f"CANDIDATE_PATH_AMBIGUOUS:{path}")
    if not raw:
        if cache is not None:
            cache[key] = None
        return None
    header, found_path = raw.rstrip(b"\n").split(b"\t", 1)
    mode, kind, blob, size_raw = header.decode("ascii").split()
    require(kind == "blob" and found_path.decode("utf-8") == path, f"CANDIDATE_PATH_NOT_BLOB:{path}")
    result = {"path": path, "mode": mode, "blob": blob, "size": int(size_raw)}
    if cache is not None:
        cache[key] = dict(result)
    return result


def validate_identity(repo: Path, candidate: str, claim: Any, label: str) -> dict[str, Any]:
    path = validate_identity_claim_shape(claim, label, allowed_modes={"100644"})
    actual = candidate_entry(repo, candidate, path)
    require(actual == claim, f"{label}:IDENTITY_MISMATCH")
    raw = (repo / path).read_bytes()
    require(len(raw) == claim["size"] and git_blob(raw) == claim["blob"], f"{label}:WORKTREE_MISMATCH")
    return actual


def validate_identity_claim_shape(
    claim: Any,
    label: str,
    *,
    allowed_modes: set[str] | None = None,
    allow_zero_size: bool = False,
) -> str:
    """Type-close a claimed Git blob tuple before any value comparison."""
    exact_keys(claim, IDENTITY_KEYS, label)
    path = safe_path(claim["path"], label)
    modes = {"100644", "100755"} if allowed_modes is None else allowed_modes
    require(
        type(claim["mode"]) is str and claim["mode"] in modes,
        f"{label}:MODE_INVALID",
    )
    require(
        type(claim["blob"]) is str and SHA1.fullmatch(claim["blob"]) is not None,
        f"{label}:BLOB_INVALID",
    )
    lower = 0 if allow_zero_size else 1
    require(
        type(claim["size"]) is int
        and lower <= claim["size"] <= MAX_SNAPSHOT_BYTES,
        f"{label}:SIZE_INVALID",
    )
    return path


def validate_manifest_claim_shape(metadata: Any, label: str) -> None:
    """Type-close manifest identity/count claims before equality checks."""
    exact_keys(metadata, MANIFEST_KEYS, label)
    safe_path(metadata["path"], label)
    require(
        type(metadata["git_blob_sha1"]) is str
        and SHA1.fullmatch(metadata["git_blob_sha1"]) is not None,
        f"{label}:BLOB_INVALID",
    )
    require(
        type(metadata["bytes"]) is int
        and 0 < metadata["bytes"] <= MAX_SNAPSHOT_BYTES,
        f"{label}:BYTES_INVALID",
    )
    require(
        type(metadata["sha256"]) is str
        and SHA256.fullmatch(metadata["sha256"]) is not None,
        f"{label}:SHA256_INVALID",
    )
    require(
        type(metadata["blob_count"]) is int
        and 0 < metadata["blob_count"] <= 100_000,
        f"{label}:BLOB_COUNT_INVALID",
    )
    require(
        type(metadata["canonicalization"]) is str,
        f"{label}:CANONICALIZATION_INVALID",
    )


def validate_contract_shape(contract: Any) -> None:
    exact_keys(contract, CONTRACT_KEYS, "CONTRACT")
    require(contract["schema"] == "project-om-phase1-integration-mode-contract/v2", "SCHEMA_MISMATCH")
    require(contract["status"] == "DRAFT_REVIEW_REQUIRED", "STATUS_MISMATCH")
    require(contract["decision"] == "REJECT_PENDING_INDEPENDENT_REVIEW", "DECISION_PROMOTION")
    require(contract["authority"] == "NON_AUTHENTICATING", "AUTHORITY_PROMOTION")
    exact_keys(contract["candidate_base"], {"commit", "tree", "required_parents"}, "CANDIDATE_BASE")
    base = contract["candidate_base"]
    require(
        type(base["commit"]) is str
        and SHA1.fullmatch(base["commit"]) is not None
        and type(base["tree"]) is str
        and SHA1.fullmatch(base["tree"]) is not None
        and type(base["required_parents"]) is list
        and base["required_parents"] == [base["commit"]],
        "CANDIDATE_BASE_PARENT_LINK_MISMATCH",
    )
    exact_keys(contract["scope"], {
        "purpose", "creates_integration_head", "changes_frozen_source_heads",
        "changes_existing_workflows", "adds_dedicated_workflow",
        "changes_product_runtime", "permits_merge", "declared_additions",
    }, "SCOPE")
    scope = contract["scope"]
    require(scope["purpose"] == SCOPE_PURPOSE, "SCOPE_PURPOSE_MUTATION")
    for key in ("creates_integration_head", "changes_frozen_source_heads", "changes_existing_workflows", "changes_product_runtime", "permits_merge"):
        require(scope[key] is False, f"SCOPE_PROMOTION:{key}")
    require(scope["adds_dedicated_workflow"] is True, "NEW_DEDICATED_WORKFLOW_MUST_BE_DECLARED")
    additions = scope["declared_additions"]
    require(type(additions) is list and additions == sorted(additions), "DECLARED_ADDITIONS_NOT_SORTED")
    require(len(additions) == len(set(additions)), "DUPLICATE_DECLARED_ADDITION")
    for index, path in enumerate(additions):
        safe_path(path, f"DECLARED_ADDITION:{index}")
    revisions = contract["frozen_revisions"]
    require(type(revisions) is dict and set(revisions) == ALLOWED_MANIFEST_NAMES, "REVISION_SET_MISMATCH")
    for name, revision in revisions.items():
        exact_keys(revision, REVISION_KEYS, f"REVISION:{name}")
        require(
            type(revision["commit"]) is str
            and SHA1.fullmatch(revision["commit"]) is not None
            and type(revision["tree"]) is str
            and SHA1.fullmatch(revision["tree"]) is not None
            and type(revision["parents"]) is list
            and 0 < len(revision["parents"]) <= 4
            and all(
                type(parent) is str and SHA1.fullmatch(parent) is not None
                for parent in revision["parents"]
            ),
            f"REVISION:{name}:IDENTITY_INVALID",
        )
        validate_manifest_claim_shape(revision["manifest"], f"MANIFEST:{name}")
        require(
            revision["manifest"]["canonicalization"] == MANIFEST_CANONICALIZATION,
            f"MANIFEST_CANONICALIZATION_MUTATION:{name}",
        )
    exact_keys(contract["integration_verifier"], {
        "revision_binding", "identity", "execution", "receipt_schema",
    }, "INTEGRATION_VERIFIER")
    validate_identity_claim_shape(
        contract["integration_verifier"]["identity"],
        "INTEGRATION_VERIFIER",
        allowed_modes={"100644"},
    )
    exact_keys(contract["workflow"], {"identity", "event", "exact_head_checkout"}, "WORKFLOW")
    validate_identity_claim_shape(
        contract["workflow"]["identity"],
        "WORKFLOW",
        allowed_modes={"100644"},
    )
    require(contract["workflow"]["event"] == "pull_request", "WORKFLOW_EVENT_MUTATION")
    require(contract["workflow"]["exact_head_checkout"] is True,
            "WORKFLOW_EXACT_HEAD_CHECKOUT_REQUIRED")
    exact_keys(contract["topology_options"], {"direct_ref", "two_parent_merge"}, "TOPOLOGY_OPTIONS")
    direct = contract["topology_options"]["direct_ref"]
    merge = contract["topology_options"]["two_parent_merge"]
    exact_keys(direct, DIRECT_REF_KEYS, "TOPOLOGY_DIRECT_REF")
    exact_keys(merge, TWO_PARENT_MERGE_KEYS, "TOPOLOGY_TWO_PARENT_MERGE")
    require(
        type(direct["review_state"]) is str
        and type(direct["new_commit"]) is bool
        and type(direct["required_head_commit"]) is str
        and SHA1.fullmatch(direct["required_head_commit"]) is not None
        and type(direct["required_head_tree"]) is str
        and SHA1.fullmatch(direct["required_head_tree"]) is not None
        and type(direct["evidence_reuse"]) is str
        and type(direct["fresh_checks_required"]) is bool,
        "TOPOLOGY_DIRECT_REF:TYPE_INVALID",
    )
    require(
        type(merge["review_state"]) is str
        and type(merge["new_commit"]) is bool
        and type(merge["required_ordered_parents"]) is list
        and len(merge["required_ordered_parents"]) == 2
        and all(
            type(parent) is str and SHA1.fullmatch(parent) is not None
            for parent in merge["required_ordered_parents"]
        )
        and type(merge["required_result_tree"]) is str
        and SHA1.fullmatch(merge["required_result_tree"]) is not None
        and type(merge["evidence_reuse"]) is str
        and type(merge["fresh_checks_required"]) is bool,
        "TOPOLOGY_TWO_PARENT_MERGE:TYPE_INVALID",
    )
    require(direct == DIRECT_REF_NON_PROMOTIONAL, "DIRECT_REF_PROMOTION_OR_MUTATION")
    require(merge == TWO_PARENT_MERGE_NON_PROMOTIONAL,
            "TWO_PARENT_MERGE_PROMOTION_OR_MUTATION")
    anchor = contract["operations_history_anchor"]
    exact_keys(anchor, OPERATIONS_HISTORY_ANCHOR_KEYS, "OPERATIONS_HISTORY_ANCHOR")
    require(
        type(anchor["commit"]) is str
        and SHA1.fullmatch(anchor["commit"]) is not None
        and type(anchor["canonical_ref"]) is str
        and anchor["canonical_ref"]
        == "refs/remotes/origin/om-research-operations"
        and type(anchor["required_lineage"]) is str
        and type(anchor["merge_policy"]) is str
        and type(anchor["record_completeness_through_cycle"]) is int
        and 0 < anchor["record_completeness_through_cycle"] <= 1_000_000,
        "OPERATIONS_HISTORY_ANCHOR:TYPE_INVALID",
    )
    require(anchor == OPERATIONS_HISTORY_ANCHOR, "OPERATIONS_HISTORY_ANCHOR_MUTATION")
    boundary = contract["checkpoint_prefix_introduction_boundary"]
    exact_keys(boundary, CHECKPOINT_PREFIX_BOUNDARY_KEYS,
               "CHECKPOINT_PREFIX_INTRODUCTION_BOUNDARY")
    require(
        all(
            type(boundary[key]) is str and SHA1.fullmatch(boundary[key]) is not None
            for key in (
                "parent_commit", "parent_root_tree", "child_commit",
                "child_root_tree", "child_prefix_tree",
            )
        )
        and boundary["parent_prefix_tree"] is None
        and type(boundary["child_prefix_mode"]) is str
        and type(boundary["child_prefix_type"]) is str,
        "CHECKPOINT_PREFIX_INTRODUCTION_BOUNDARY:TYPE_INVALID",
    )
    safe_path(
        boundary["child_prefix_path"],
        "CHECKPOINT_PREFIX_INTRODUCTION_BOUNDARY",
    )
    require(boundary == CHECKPOINT_PREFIX_BOUNDARY,
            "CHECKPOINT_PREFIX_INTRODUCTION_BOUNDARY_MUTATION")
    negative = contract["negative_evidence"]
    approvals = contract["bounded_approvals"]
    require(type(negative) is list and len(negative) > 0, "NEGATIVE_EVIDENCE_REQUIRED")
    require(type(approvals) is list and len(approvals) > 0, "BOUNDED_APPROVAL_REQUIRED")
    for ledger_name, records, results in (
        ("NEGATIVE_EVIDENCE", negative, {"FAILED", "REJECTED"}),
        ("BOUNDED_APPROVAL", approvals, {
            "PASS_BOUNDED_RUNTIME_INVENTORY",
            "PASS_BOUNDED_SCHEMA_TYPE_CLOSURE",
        }),
    ):
        for index, item in enumerate(records):
            label = f"{ledger_name}:{index}"
            exact_keys(item, SCOPED_EVIDENCE_KEYS, label)
            require(
                type(item["scope"]) is str and item["scope"] != ""
                and type(item["cycle"]) is int and item["cycle"] > 0
                and type(item["pr"]) is int and item["pr"] > 0
                and type(item["head"]) is str and SHA1.fullmatch(item["head"]) is not None
                and item["result"] in results
                and type(item["reason"]) is str and item["reason"] != ""
                and type(item["operations_commit"]) is str
                and SHA1.fullmatch(item["operations_commit"]) is not None
                and type(item["checkpoint_blob"]) is str
                and SHA1.fullmatch(item["checkpoint_blob"]) is not None
                and type(item["checkpoint_bytes"]) is int and item["checkpoint_bytes"] > 0,
                f"{label}:INVALID",
            )
            safe_path(item["checkpoint_path"], label)
    dissent = contract["unresolved_dissent"]
    exact_keys(dissent, {"synthesizer", "metrology", "safety"}, "UNRESOLVED_DISSENT")
    require(all(type(value) is str and value != "" for value in dissent.values()),
            "UNRESOLVED_DISSENT_REQUIRED")
    falsification = contract["falsification_conditions"]
    require(type(falsification) is list and len(falsification) > 0
            and all(type(value) is str and value != "" for value in falsification),
            "FALSIFICATION_CONDITIONS_REQUIRED")
    for name in SEMANTIC_LEDGER_SHA256:
        require(
            canonical_value_sha256(contract[name]) == SEMANTIC_LEDGER_SHA256[name],
            f"SEMANTIC_LEDGER_MUTATION:{name}",
        )
    negative_order = [item["cycle"] for item in negative]
    require(
        negative_order == sorted(negative_order),
        "NEGATIVE_EVIDENCE_NOT_CANONICALLY_ORDERED",
    )
    negative_identities = [
        (item["operations_commit"], item["checkpoint_path"], item["head"], item["pr"])
        for item in negative
    ]
    require(
        len(negative_identities) == len(set(negative_identities)),
        "NEGATIVE_EVIDENCE_DUPLICATE_RECORD",
    )
    final_negative = negative[-1]
    require(
        final_negative["cycle"] == anchor["record_completeness_through_cycle"]
        and final_negative["operations_commit"] == anchor["commit"],
        "NEGATIVE_EVIDENCE_ANCHOR_COMPLETENESS_MISMATCH",
    )
    exact_keys(contract["gates"], {
        "publisher_authenticated_source_bodies", "vishnu", "mahesh", "phase1",
        "scientific_or_physical_authorization",
    }, "GATES")
    gates = contract["gates"]
    require(
        type(gates["publisher_authenticated_source_bodies"]) is str
        and type(gates["vishnu"]) is str
        and type(gates["mahesh"]) is str
        and type(gates["phase1"]) is str
        and type(gates["scientific_or_physical_authorization"]) is bool,
        "GATES:TYPE_INVALID",
    )
    require(gates == {
        "publisher_authenticated_source_bodies": "0/4", "vishnu": "NOT_GRANTED",
        "mahesh": "DIGITAL_ONLY", "phase1": "IN_PROGRESS",
        "scientific_or_physical_authorization": False,
    }, "GATE_PROMOTION")


def validate_scoped_evidence_provenance(
    repo: Path,
    records: Any,
    label: str,
    canonical_operations_chain: set[str],
    *,
    commit_cache: dict[str, tuple[str, tuple[str, ...]]] | None = None,
    path_cache: dict[tuple[str, str], dict[str, Any] | None] | None = None,
    checkpoint_index: CheckpointPrefixIndex | None = None,
) -> list[dict[str, Any]]:
    require(type(records) is list and len(records) > 0, f"{label}:RECORDS_REQUIRED")
    commit_cache = {} if commit_cache is None else commit_cache
    path_cache = {} if path_cache is None else path_cache
    resolved: list[dict[str, Any]] = []
    for index, item in enumerate(records):
        item_label = f"{label}:{index}"
        require(object_type(repo, item["head"]) == "commit", f"{item_label}:HEAD_NOT_COMMIT")
        require(
            object_type(repo, item["operations_commit"]) == "commit",
            f"{item_label}:OPERATIONS_COMMIT_NOT_COMMIT",
        )
        require(
            item["operations_commit"] in canonical_operations_chain,
            f"{item_label}:OPERATIONS_COMMIT_OUTSIDE_CANONICAL_FIRST_PARENT_CHAIN",
        )
        _, operations_parents = commit_identity(
            repo, item["operations_commit"], cache=commit_cache
        )
        require(
            len(operations_parents) == 1,
            f"{item_label}:PUBLISHING_COMMIT_SINGLE_PARENT_REQUIRED",
        )
        checkpoint_path = safe_path(item["checkpoint_path"], item_label)
        checkpoint = (
            candidate_entry(
                repo, item["operations_commit"], checkpoint_path, cache=path_cache
            )
            if checkpoint_index is None
            else checkpoint_index.entry(item["operations_commit"], checkpoint_path)
        )
        require(checkpoint is not None, f"{item_label}:CHECKPOINT_REQUIRED")
        require(
            checkpoint["blob"] == item["checkpoint_blob"]
            and checkpoint["size"] == item["checkpoint_bytes"],
            f"{item_label}:CHECKPOINT_PROVENANCE_MISMATCH",
        )
        require(
            checkpoint["mode"] == "100644",
            f"{item_label}:CHECKPOINT_MODE_NOT_REGULAR_NONEXECUTABLE:{checkpoint['mode']}",
        )
        require(
            object_type(repo, item["checkpoint_blob"]) == "blob",
            f"{item_label}:CHECKPOINT_BLOB_NOT_BLOB",
        )
        parent_entry = (
            tree_path_entry(
                repo, operations_parents[0], checkpoint_path, cache=path_cache
            )
            if checkpoint_index is None
            else checkpoint_index.entry(operations_parents[0], checkpoint_path)
        )
        require(
            parent_entry is None,
            f"{item_label}:CHECKPOINT_NOT_INTRODUCED_BY_PUBLISHING_COMMIT",
        )
        pre_event_ancestors_checked = assert_path_absent_in_complete_ancestry(
            repo, operations_parents[0], checkpoint_path, item_label,
            commit_cache=commit_cache, path_cache=path_cache,
            checkpoint_index=checkpoint_index,
        )
        resolved.append({
            "scope": item["scope"], "cycle": item["cycle"], "pr": item["pr"],
            "head": item["head"], "result": item["result"],
            "operations_commit": item["operations_commit"],
            "operations_parent": operations_parents[0],
            "checkpoint": checkpoint,
            "pre_event_ancestors_checked": pre_event_ancestors_checked,
        })
    return resolved


def assert_path_absent_in_complete_ancestry(
    repo: Path,
    start: str,
    path: str,
    label: str,
    *,
    budget: AncestryTraversalBudget | None = None,
    commit_cache: dict[str, tuple[str, tuple[str, ...]]] | None = None,
    path_cache: dict[tuple[str, str], dict[str, Any] | None] | None = None,
    checkpoint_index: CheckpointPrefixIndex | None = None,
) -> dict[str, Any]:
    """Prove a checkpoint path never existed before its claimed publishing event."""
    traversal = budget if budget is not None else AncestryTraversalBudget()
    pending = [start]
    seen: set[str] = set()
    while pending:
        current = pending.pop()
        if current in seen:
            continue
        seen.add(current)
        traversal.visit_node()
        indexed_entry = (
            tree_path_entry(
                repo, current, path, budget=traversal, cache=path_cache
            )
            if checkpoint_index is None
            else checkpoint_index.entry(current, path)
        )
        require(
            indexed_entry is None,
            f"{label}:CHECKPOINT_PATH_PREVIOUSLY_EXISTED:{current}",
        )
        _, parents = commit_identity(
            repo, current, budget=traversal, cache=commit_cache
        )
        traversal.add_edges(len(parents))
        pending.extend(reversed(parents))
    receipt = traversal.receipt()
    receipt["checkpoint_index_lookups"] = len(seen)
    receipt["checkpoint_index_shared"] = checkpoint_index is not None
    return receipt


def first_parent_prefix(
    repo: Path,
    anchor: str,
    required_event_commits: list[str],
    *,
    commit_cache: dict[str, tuple[str, tuple[str, ...]]] | None = None,
) -> list[str]:
    require(
        object_type(repo, anchor) == "commit", "OPERATIONS_HISTORY_ANCHOR_NOT_COMMIT"
    )
    require(
        type(required_event_commits) is list and len(required_event_commits) > 0,
        "OPERATIONS_HISTORY_REQUIRED_EVENTS_MISSING",
    )
    require(
        all(type(value) is str and SHA1.fullmatch(value) is not None
            for value in required_event_commits),
        "OPERATIONS_HISTORY_REQUIRED_EVENT_INVALID",
    )
    remaining = set(required_event_commits)
    chain: list[str] = []
    seen: set[str] = set()
    current = anchor
    while True:
        require(current not in seen, "OPERATIONS_HISTORY_FIRST_PARENT_CYCLE")
        seen.add(current)
        chain.append(current)
        remaining.discard(current)
        _, parents = commit_identity(repo, current, cache=commit_cache)
        if len(parents) == 0 and remaining:
            raise VerificationError(
                "OPERATIONS_HISTORY_EVENT_OUTSIDE_CANONICAL_FIRST_PARENT_CHAIN:"
                + ",".join(sorted(remaining))
            )
        require(
            len(parents) == 1,
            f"OPERATIONS_HISTORY_NONLINEAR_REQUIRED_PREFIX:{current}",
        )
        if not remaining:
            break
        current = parents[0]
    require(
        not remaining,
        "OPERATIONS_HISTORY_EVENT_OUTSIDE_CANONICAL_FIRST_PARENT_CHAIN:"
        + ",".join(sorted(remaining)),
    )
    return chain


def validate_operations_history_chain(
    repo: Path,
    anchor_claim: Any,
    required_event_commits: list[str],
    *,
    commit_cache: dict[str, tuple[str, tuple[str, ...]]] | None = None,
) -> list[str]:
    exact_keys(
        anchor_claim, OPERATIONS_HISTORY_ANCHOR_KEYS, "OPERATIONS_HISTORY_ANCHOR"
    )
    require(
        anchor_claim == OPERATIONS_HISTORY_ANCHOR,
        "OPERATIONS_HISTORY_ANCHOR_MUTATION",
    )
    return first_parent_prefix(
        repo, anchor_claim["commit"], required_event_commits,
        commit_cache=commit_cache,
    )


def collect_complete_ancestry_for_checkpoint_index(
    repo: Path,
    anchor: str,
    *,
    commit_cache: dict[str, tuple[str, tuple[str, ...]]],
) -> tuple[
    tuple[str, ...], dict[str, tuple[str, ...]], dict[str, str], dict[str, Any]
]:
    """Collect the exact reachable DAG once; proofs retain separate counters."""
    traversal = AncestryTraversalBudget()
    pending = [anchor]
    ordered: list[str] = []
    parents_by_commit: dict[str, tuple[str, ...]] = {}
    root_tree_by_commit: dict[str, str] = {}
    seen: set[str] = set()
    while pending:
        current = pending.pop()
        if current in seen:
            continue
        seen.add(current)
        traversal.visit_node()
        root_tree, parents = commit_identity(
            repo, current, budget=traversal, cache=commit_cache
        )
        traversal.add_edges(len(parents))
        ordered.append(current)
        parents_by_commit[current] = tuple(parents)
        root_tree_by_commit[current] = root_tree
        pending.extend(reversed(parents))
    return (
        tuple(ordered), parents_by_commit, root_tree_by_commit, traversal.receipt()
    )


def _checkpoint_added_paths(
    repo: Path,
    commit: str,
    parent: str,
    *,
    budget: AncestryTraversalBudget,
    checkpoint_index: CheckpointPrefixIndex | None = None,
) -> list[str]:
    if checkpoint_index is not None:
        current_entries = {
            entry["path"]: entry
            for entry in checkpoint_index.checkpoint_entries_for_commit(commit)
        }
        parent_entries = {
            entry["path"]: entry
            for entry in checkpoint_index.checkpoint_entries_for_commit(parent)
        }
        removed = sorted(set(parent_entries) - set(current_entries))
        require(not removed, "SCOPED_CHECKPOINT_REMOVAL:" + ",".join(removed))
        changed = sorted(
            path for path in set(current_entries) & set(parent_entries)
            if current_entries[path] != parent_entries[path]
        )
        require(not changed, "SCOPED_CHECKPOINT_MUTATION:" + ",".join(changed))
        return sorted(set(current_entries) - set(parent_entries))
    raw = run_git(
        repo, "diff-tree", "--no-commit-id", "--name-status", "-r", "-z",
        parent, commit, "--", CHECKPOINT_PREFIX, budget=budget,
    )
    fields = raw.split(b"\0")
    if fields and fields[-1] == b"":
        fields.pop()
    require(len(fields) % 2 == 0, "OPERATIONS_CHECKPOINT_DIFF_MALFORMED")
    added: list[str] = []
    for offset in range(0, len(fields), 2):
        try:
            status = fields[offset].decode("ascii", "strict")
            path = fields[offset + 1].decode("utf-8", "strict")
        except UnicodeError as exc:
            raise VerificationError("OPERATIONS_CHECKPOINT_DIFF_ENCODING") from exc
        if CHECKPOINT_PATH.fullmatch(path) is None:
            continue
        require(status == "A", "SCOPED_CHECKPOINT_NOT_PURE_ADDITION:" + path)
        added.append(path)
    return added


def _parse_checkpoint_identity(
    repo: Path,
    commit: str,
    path: str,
    *,
    budget: AncestryTraversalBudget,
    path_cache: dict[tuple[str, str], dict[str, Any] | None] | None = None,
    checkpoint_index: CheckpointPrefixIndex | None = None,
) -> dict[str, Any]:
    match = CHECKPOINT_PATH.fullmatch(path)
    require(match is not None, "SCOPED_CHECKPOINT_PATH_SCHEMA_MISMATCH")
    cycle = int(match.group("cycle"))
    pr = int(match.group("pr"))
    entry = (
        tree_path_entry(repo, commit, path, budget=budget, cache=path_cache)
        if checkpoint_index is None
        else checkpoint_index.entry(commit, path)
    )
    require(entry is not None, "SCOPED_CHECKPOINT_ENTRY_REQUIRED")
    require(entry["mode"] == "100644", "SCOPED_CHECKPOINT_MODE_NOT_REGULAR")
    require(entry["size"] <= MAX_CHECKPOINT_BYTES,
            "SCOPED_CHECKPOINT_BYTE_BUDGET_EXCEEDED")
    raw = run_git(repo, "cat-file", "blob", entry["blob"], budget=budget)
    require(len(raw) == entry["size"], "SCOPED_CHECKPOINT_SIZE_MISMATCH")
    try:
        text = raw.decode("utf-8", "strict")
    except UnicodeError as exc:
        raise VerificationError("SCOPED_CHECKPOINT_UTF8_REQUIRED") from exc
    lines = text.splitlines()
    require(bool(lines) and re.match(
        rf"^# Cycle {cycle}(?: |$)", lines[0]
    ) is not None, "SCOPED_CHECKPOINT_HEADING_MISMATCH")
    _validate_checkpoint_cycle_id_and_pr(path, lines, cycle, pr)
    _validate_checkpoint_verdict(
        path, lines, cycle, pr, commit, entry["blob"]
    )
    return {
        "cycle": cycle,
        "pr": pr,
        "operations_commit": commit,
        "checkpoint_path": path,
        "checkpoint_blob": entry["blob"],
        "checkpoint_bytes": entry["size"],
    }


def _validate_checkpoint_verdict(
    path: str,
    lines: list[str],
    cycle: int,
    pr: int,
    operations_commit: str,
    checkpoint_blob: str,
) -> None:
    """Bind the sole historical lifecycle-only failure family exactly."""
    verdict_prefix = "- Overall verdict: `"
    review_verdict_prefix = "- **Overall verdict:** `"
    lifecycle_prefix = "- **Lifecycle:** `"
    exact_verdicts = [
        line for line in lines
        if line.startswith(verdict_prefix) and line.endswith("`")
    ]
    exact_lifecycles = [
        line for line in lines
        if line.startswith(lifecycle_prefix) and line.endswith("`")
    ]
    exact_review_verdicts = [
        line for line in lines
        if line.startswith(review_verdict_prefix) and line.endswith("`")
    ]
    declarations: list[str] = []
    for line in lines:
        without_controls = "".join(
            character for character in line
            if unicodedata.category(character) not in {"Cc", "Cf"}
        )
        normalized = " ".join(
            unicodedata.normalize("NFKC", without_controls).casefold().split()
        )
        declaration_like = any(normalized.startswith(prefix) for prefix in (
            "- overall verdict:", "- **overall verdict:**",
            "- lifecycle:", "- **lifecycle:**",
        ))
        if not declaration_like:
            continue
        require(without_controls == line,
                "SCOPED_CHECKPOINT_VERDICT_CONTROL_CHARACTER_REJECTED")
        require(line.isascii(),
                "SCOPED_CHECKPOINT_VERDICT_NON_ASCII_REJECTED")
        declarations.append(line)

    compatibility = EXACT_FAILURE_LIFECYCLE_CHECKPOINTS.get(cycle)
    reviewed = EXACT_REVIEW_LIFECYCLE_CHECKPOINTS.get(cycle)
    if compatibility is None and reviewed is None:
        require(len(declarations) == 1 and len(exact_verdicts) == 1,
                "SCOPED_CHECKPOINT_VERDICT_SCHEMA_MISMATCH")
        return

    if reviewed is not None:
        require(
            path == reviewed["path"]
            and pr == reviewed["pr"]
            and operations_commit == reviewed["operations_commit"]
            and checkpoint_blob == reviewed["blob"],
            "SCOPED_CHECKPOINT_REVIEW_LIFECYCLE_IDENTITY_MISMATCH",
        )
        expected_lifecycle = f"{lifecycle_prefix}{reviewed['lifecycle']}`"
        expected_verdict = f"{review_verdict_prefix}{reviewed['verdict']}`"
        require(
            len(declarations) == 2
            and exact_lifecycles == [expected_lifecycle]
            and exact_review_verdicts == [expected_verdict]
            and not exact_verdicts,
            "SCOPED_CHECKPOINT_REVIEW_LIFECYCLE_SCHEMA_MISMATCH",
        )
        return

    require(
        path == compatibility["path"]
        and pr == compatibility["pr"]
        and operations_commit == compatibility["operations_commit"]
        and checkpoint_blob == compatibility["blob"],
        "SCOPED_CHECKPOINT_FAILURE_LIFECYCLE_IDENTITY_MISMATCH",
    )
    expected = f"{lifecycle_prefix}{EXACT_FAILURE_LIFECYCLE}`"
    require(
        len(declarations) == 1
        and not exact_verdicts
        and exact_lifecycles == [expected],
        "SCOPED_CHECKPOINT_FAILURE_LIFECYCLE_SCHEMA_MISMATCH",
    )


def _validate_checkpoint_cycle_id_and_pr(
    path: str, lines: list[str], cycle: int, pr: int
) -> None:
    """Accept only the two historical Cycle-ID forms and bind the declared PR."""
    match = CHECKPOINT_PATH.fullmatch(path)
    require(match is not None, "SCOPED_CHECKPOINT_PATH_SCHEMA_MISMATCH")
    stem = PurePosixPath(path).stem
    canonical_cycle_id = f"{match.group('stamp')}-cycle{cycle}"
    plain_prefix = "- Cycle ID: `"
    bold_prefix = "- **Cycle ID:** `"
    cycle_id_lines = [
        (line, prefix)
        for line in lines
        for prefix in (plain_prefix, bold_prefix)
        if line.startswith(prefix)
    ]
    require(len(cycle_id_lines) == 1 and cycle_id_lines[0][0].endswith("`"),
            "SCOPED_CHECKPOINT_CYCLE_ID_SCHEMA_MISMATCH")
    cycle_id_line, cycle_id_prefix = cycle_id_lines[0]
    require(
        (217 <= cycle <= 225 and cycle_id_prefix == bold_prefix)
        or (not 217 <= cycle <= 225 and cycle_id_prefix == plain_prefix),
        "SCOPED_CHECKPOINT_CYCLE_ID_LABEL_FAMILY_MISMATCH",
    )
    cycle_id = cycle_id_line[len(cycle_id_prefix):-1]
    parsed_cycle_id = CHECKPOINT_CYCLE_ID.fullmatch(canonical_cycle_id)
    require(
        parsed_cycle_id is not None
        and int(parsed_cycle_id.group("cycle")) == cycle
        and canonical_cycle_id == f"{match.group('stamp')}-cycle{match.group('cycle')}",
        "SCOPED_CHECKPOINT_CYCLE_ID_COMPONENT_MISMATCH",
    )
    short_form = cycle_id == canonical_cycle_id
    full_stem_form = cycle_id == stem
    require(short_form or full_stem_form,
            "SCOPED_CHECKPOINT_CYCLE_ID_MISMATCH")
    expected_prefix = f"{canonical_cycle_id}-pr{pr}-"
    require(stem.startswith(expected_prefix),
            "SCOPED_CHECKPOINT_FILENAME_PR_BINDING_MISMATCH")
    if full_stem_form:
        require(cycle_id.startswith(expected_prefix),
                "SCOPED_CHECKPOINT_FULL_STEM_PR_BINDING_MISMATCH")
    else:
        require(stem != canonical_cycle_id and stem.startswith(expected_prefix),
                "SCOPED_CHECKPOINT_LEGACY_SUFFIX_REQUIRED")

    matches_by_family: list[list[int]] = [
        [] for _ in CHECKPOINT_DECLARED_PR_PATTERNS
    ]
    for line in lines:
        strict_matches: list[tuple[int, int]] = []
        for family, pattern in enumerate(CHECKPOINT_DECLARED_PR_PATTERNS):
            found = pattern.match(line)
            if found is not None:
                strict_matches.append((family, int(found.group("pr"))))
        without_controls = "".join(
            character for character in line
            if unicodedata.category(character) not in {"Cc", "Cf"}
        )
        normalized = " ".join(
            unicodedata.normalize("NFKC", without_controls).casefold().split()
        )
        declaration_like = not line[:1].isspace() and (
            any(normalized.startswith(label)
                for label in CHECKPOINT_DECLARATION_NORMALIZED_LABELS)
            or (
                normalized.startswith("# cycle ")
                and " pr #" in normalized
            )
            or (
                normalized.startswith("draft pr #")
                and " is " in normalized
            )
        )
        if declaration_like:
            controls = [
                character for character in line
                if unicodedata.category(character) in {"Cc", "Cf"}
            ]
            require(
                not controls,
                "SCOPED_CHECKPOINT_DECLARATION_CONTROL_CHARACTER_REJECTED",
            )
            non_ascii = [character for character in line if ord(character) > 127]
            require(
                not non_ascii or (
                    len(strict_matches) == 1
                    and all(character == "—" for character in non_ascii)
                ),
                "SCOPED_CHECKPOINT_DECLARATION_NON_ASCII_REJECTED",
            )
            require(
                len(strict_matches) == 1,
                "SCOPED_CHECKPOINT_DECLARATION_NORMALIZATION_AMBIGUITY",
            )
        for family, value in strict_matches:
            matches_by_family[family].append(value)
    for values in matches_by_family:
        require(len(values) <= 1,
                "SCOPED_CHECKPOINT_DECLARATION_FAMILY_DUPLICATE")
    declared_prs = [value for values in matches_by_family for value in values]
    require(
        1 <= len(declared_prs) <= MAX_CHECKPOINT_DECLARATIONS,
        "SCOPED_CHECKPOINT_DECLARED_PR_CARDINALITY",
    )
    require(len(set(declared_prs)) == 1,
            "SCOPED_CHECKPOINT_DECLARED_PR_CONFLICT")
    require(declared_prs[0] == pr,
            "SCOPED_CHECKPOINT_DECLARED_PR_MISMATCH")


def derive_operations_checkpoint_ledger(
    repo: Path,
    anchor: str,
    completeness_cycle: int,
    *,
    budget: AncestryTraversalBudget | None = None,
    commit_cache: dict[str, tuple[str, tuple[str, ...]]] | None = None,
    path_cache: dict[tuple[str, str], dict[str, Any] | None] | None = None,
    checkpoint_index: CheckpointPrefixIndex | None = None,
) -> dict[str, Any]:
    """Derive the closed Cycle 197..anchor checkpoint ledger from Git history."""
    require(type(completeness_cycle) is int,
            "OPERATIONS_COMPLETENESS_CYCLE_TYPE_INVALID")
    require(completeness_cycle >= DERIVED_LEDGER_FIRST_CYCLE,
            "OPERATIONS_COMPLETENESS_CYCLE_RANGE_INVALID")
    traversal = budget if budget is not None else AncestryTraversalBudget()
    current = anchor
    seen: set[str] = set()
    derived: list[dict[str, Any]] = []
    expected_cycles = set(range(DERIVED_LEDGER_FIRST_CYCLE, completeness_cycle + 1))
    while expected_cycles:
        require(current not in seen, "OPERATIONS_DERIVATION_FIRST_PARENT_CYCLE")
        seen.add(current)
        traversal.visit_node()
        _, parents = commit_identity(
            repo, current, budget=traversal, cache=commit_cache
        )
        traversal.add_edges(len(parents))
        require(len(parents) == 1,
                f"OPERATIONS_DERIVATION_NONLINEAR_PREFIX:{current}")
        parent = parents[0]
        for path in _checkpoint_added_paths(
            repo, current, parent, budget=traversal,
            checkpoint_index=checkpoint_index,
        ):
            identity = _parse_checkpoint_identity(
                repo, current, path, budget=traversal, path_cache=path_cache,
                checkpoint_index=checkpoint_index,
            )
            cycle = identity["cycle"]
            if DERIVED_LEDGER_FIRST_CYCLE <= cycle <= completeness_cycle:
                require(cycle in expected_cycles,
                        f"OPERATIONS_DERIVATION_DUPLICATE_CYCLE:{cycle}")
                expected_cycles.remove(cycle)
                derived.append(identity)
        current = parent
    derived.sort(key=lambda item: item["cycle"])
    require(
        [item["cycle"] for item in derived]
        == list(range(DERIVED_LEDGER_FIRST_CYCLE, completeness_cycle + 1)),
        "OPERATIONS_DERIVATION_CYCLE_GAP",
    )
    return {"records": derived, "traversal": traversal.receipt()}


def validate_derived_checkpoint_bijection(
    derived: list[dict[str, Any]],
    negative: list[dict[str, Any]],
    approvals: list[dict[str, Any]],
) -> dict[str, Any]:
    authored = negative + approvals
    terminal: list[dict[str, Any]] = []
    for event in derived:
        matches = [
            record for record in authored
            if record["cycle"] == event["cycle"] and record["pr"] == event["pr"]
        ]
        require(len(matches) == 1,
                f"DERIVED_CHECKPOINT_LEDGER_CARDINALITY:{event['cycle']}")
        terminal.append(matches[0])
    derived_identities = [
        tuple(event[key] for key in (
            "cycle", "pr", "operations_commit", "checkpoint_path",
            "checkpoint_blob", "checkpoint_bytes",
        ))
        for event in derived
    ]
    authored_identities = [
        tuple(record[key] for key in (
            "cycle", "pr", "operations_commit", "checkpoint_path",
            "checkpoint_blob", "checkpoint_bytes",
        ))
        for record in terminal
    ]
    require(authored_identities == derived_identities,
            "DERIVED_CHECKPOINT_LEDGER_BIJECTION_MISMATCH")
    terminal_keys = {(item["cycle"], item["pr"]) for item in derived}
    extra_terminal = [
        record for record in authored
        if DERIVED_LEDGER_FIRST_CYCLE <= record["cycle"] <= derived[-1]["cycle"]
        and (record["cycle"], record["pr"]) not in terminal_keys
        and record["scope"] == "INTEGRATION_CONTRACT_REVIEW"
    ]
    require(not extra_terminal, "DERIVED_CHECKPOINT_LEDGER_EXTRA_AUTHORED_EVENT")
    return {
        "first_cycle": derived[0]["cycle"],
        "last_cycle": derived[-1]["cycle"],
        "derived_record_count": len(derived),
        "bijection": "EXACT",
    }


AUDIT_ROOT = Path("/tmp/project-om-phase1-integration-cycle201")
CPYTHON_SOURCE_NAME = "Python-3.12.14.tar.xz"
CPYTHON_SOURCE_BYTES = 20820300
CPYTHON_SOURCE_SHA256 = "5c8462af5790baf43a321a1559dbe0db06d1be4300fb85fb53c40060668e548a"
CPYTHON_SOURCE_PATH = AUDIT_ROOT / "runtime" / CPYTHON_SOURCE_NAME
RUNTIME_PYCACHE_ROOT = AUDIT_ROOT / "runtime-pycache"
MAX_RUNTIME_ARCHIVE_MEMBERS = 10000
MAX_RUNTIME_ARCHIVE_BYTES = 512 * 1024 * 1024
MAX_PURE_PYTHON_MODULES = 512
MAX_PURE_PYTHON_BYTES = 32 * 1024 * 1024
RUNTIME_POLICY_PATHS = {
    "tools/verify_phase1_integration_mode_contract.py",
    "tests/test_phase1_integration_repository_verifier.py",
}
FROZEN_REGISTRY_SOURCE_CONTRACT = {
    "Python/frozen.c": {
        "bytes": 8283,
        "sha256": "ff2d5e301f1725c013788f30882fd48127a9ecfe891bfaa592cc08c284d4f79f",
    },
    "Tools/build/deepfreeze.py": {
        "bytes": 19405,
        "sha256": "a1b03b36b66baef41d700c3ceee68ede7588c843b935c786df298ad6b489b8d0",
    },
}
DEEPFREEZE_SOURCE_FROM_CACHE_NORMALIZATION = (
    "SOURCE_FROM_CACHE_FROZENSET_2_3_TO_SORTED_TUPLE_2_3"
)
RENAMED_FROZEN_MODULE_INVENTORY_CONTRACT = (
    {
        "registry_key": "_collections_abc", "object_name": "collections.abc",
        "owner_registry_key": "collections.abc", "object_relation": "DISTINCT_OBJECT",
        "frozen_spec_name": "_collections_abc", "frozen_origin": "frozen",
        "frozen_loader": "FrozenImporter", "module_source_path": "_collections_abc.py",
        "module_source_bytes": 32089,
        "module_source_sha256": "d4945c8410c4bab351741b04bca3de066f7c27ed7e38df89e206a96617102ffb",
        "owner_spec_name": "collections.abc", "owner_origin": "SOURCE_FILE",
        "owner_loader": "SourceFileLoader", "owner_source_path": "collections/abc.py",
        "owner_source_bytes": 119,
        "owner_source_sha256": "9cb4208f99128a0489b6c8e6c61637617dd7d4250c59e065491957eda084dd10",
        "source_graph_normalization": "NONE",
        "code_graph_sha256": "33cace6ec7b4ee6cc8b2902a13b0a4d3b0aa4e2e9548e7e581f68931d1c97387",
    },
    {
        "registry_key": "_frozen_importlib", "object_name": "importlib._bootstrap",
        "owner_registry_key": "importlib._bootstrap", "object_relation": "SAME_OBJECT",
        "frozen_spec_name": "_frozen_importlib", "frozen_origin": "frozen",
        "frozen_loader": "FrozenImporter", "module_source_path": "importlib/_bootstrap.py",
        "module_source_bytes": 57057,
        "module_source_sha256": "d112d54b7831cf4a818d4841d5ff8003b54df220a6dabafa61f67d7c7a5603f7",
        "owner_spec_name": "_frozen_importlib", "owner_origin": "frozen",
        "owner_loader": "FrozenImporter", "owner_source_path": "importlib/_bootstrap.py",
        "owner_source_bytes": 57057,
        "owner_source_sha256": "d112d54b7831cf4a818d4841d5ff8003b54df220a6dabafa61f67d7c7a5603f7",
        "source_graph_normalization": "NONE",
        "code_graph_sha256": "593610015b428163abf66922e76ae28a35cfdfea40a683143294f06f46582767",
    },
    {
        "registry_key": "_frozen_importlib_external",
        "object_name": "importlib._bootstrap_external",
        "owner_registry_key": "importlib._bootstrap_external", "object_relation": "SAME_OBJECT",
        "frozen_spec_name": "_frozen_importlib_external", "frozen_origin": "frozen",
        "frozen_loader": "FrozenImporter",
        "module_source_path": "importlib/_bootstrap_external.py",
        "module_source_bytes": 69428,
        "module_source_sha256": "e6ad72f3f0f9b65c99ab52598cd02ab748511dcdce1dd51f18dace9be9a680c6",
        "owner_spec_name": "_frozen_importlib_external", "owner_origin": "frozen",
        "owner_loader": "FrozenImporter", "owner_source_path": "importlib/_bootstrap_external.py",
        "owner_source_bytes": 69428,
        "owner_source_sha256": "e6ad72f3f0f9b65c99ab52598cd02ab748511dcdce1dd51f18dace9be9a680c6",
        "source_graph_normalization": DEEPFREEZE_SOURCE_FROM_CACHE_NORMALIZATION,
        "code_graph_sha256": "9478fef8e63894ee8fcaf5acfb9df19d0f551c497af60ae93cdcea0eecae8861",
    },
    {
        "registry_key": "os.path", "object_name": "posixpath",
        "owner_registry_key": "posixpath", "object_relation": "SAME_OBJECT",
        "frozen_spec_name": "posixpath", "frozen_origin": "frozen",
        "frozen_loader": "FrozenImporter", "module_source_path": "posixpath.py",
        "module_source_bytes": 17356,
        "module_source_sha256": "03825681086638649a43480954f7f6a16b4da3bd41ece956864ae96e4f795cd9",
        "owner_spec_name": "posixpath", "owner_origin": "frozen",
        "owner_loader": "FrozenImporter", "owner_source_path": "posixpath.py",
        "owner_source_bytes": 17356,
        "owner_source_sha256": "03825681086638649a43480954f7f6a16b4da3bd41ece956864ae96e4f795cd9",
        "source_graph_normalization": "NONE",
        "code_graph_sha256": "d67f3821a72a672b4b95e02e956ac55da066bab06ef98bfa2dd4d10dc1fb2a30",
    },
)
RENAMED_FROZEN_MODULE_KEYS = tuple(
    entry["registry_key"] for entry in RENAMED_FROZEN_MODULE_INVENTORY_CONTRACT
)
require(RENAMED_FROZEN_MODULE_KEYS == tuple(sorted(RENAMED_FROZEN_MODULE_KEYS)),
        "RENAMED_FROZEN_CONTRACT_ORDER_INVALID")


def _regular_identity(path: Path) -> dict[str, Any]:
    absolute = path.absolute()
    metadata = absolute.lstat()
    resolved = absolute.resolve(strict=True)
    require(absolute == resolved and stat.S_ISREG(metadata.st_mode), "RUNTIME_REGULAR_FILE_REQUIRED")
    raw = resolved.read_bytes()
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def _identity_aggregate(values: Mapping[str, Mapping[str, Any]]) -> str:
    digest = hashlib.sha256()
    for name in sorted(values):
        item = values[name]
        digest.update(name.encode("utf-8"))
        digest.update(b"\0")
        digest.update(str(item["bytes"]).encode("ascii"))
        digest.update(b"\0")
        digest.update(str(item["sha256"]).encode("ascii"))
        digest.update(b"\n")
    return digest.hexdigest()


def _load_cpython_source_index() -> tuple[dict[str, bytes], dict[str, Any]]:
    try:
        entries = sorted(item.name for item in CPYTHON_SOURCE_PATH.parent.iterdir())
    except OSError as exc:
        raise VerificationError("CPYTHON_SOURCE_ARCHIVE_MISSING") from exc
    require(entries == [CPYTHON_SOURCE_NAME], "EXACT_SINGLE_CPYTHON_SOURCE_ARCHIVE_REQUIRED")
    identity = _regular_identity(CPYTHON_SOURCE_PATH)
    require(identity == {"bytes": CPYTHON_SOURCE_BYTES, "sha256": CPYTHON_SOURCE_SHA256},
            "CPYTHON_SOURCE_ARCHIVE_IDENTITY_MISMATCH")
    source: dict[str, bytes] = {}
    member_count = expanded_bytes = 0
    root_prefix = "Python-3.12.14/"
    lib_prefix = root_prefix + "Lib/"
    frozen_registry_sources: dict[str, dict[str, Any]] = {}
    try:
        with tarfile.open(CPYTHON_SOURCE_PATH, mode="r:xz") as archive:
            for member in archive:
                member_count += 1
                require(member_count <= MAX_RUNTIME_ARCHIVE_MEMBERS,
                        "CPYTHON_SOURCE_MEMBER_BUDGET_EXCEEDED")
                require(member.size >= 0, "CPYTHON_SOURCE_NEGATIVE_MEMBER_SIZE")
                expanded_bytes += member.size
                require(expanded_bytes <= MAX_RUNTIME_ARCHIVE_BYTES,
                        "CPYTHON_SOURCE_BYTE_BUDGET_EXCEEDED")
                name = member.name.rstrip("/")
                if name.startswith(lib_prefix) and name.endswith(".py"):
                    relative = safe_path(name[len(lib_prefix):], "CPYTHON_MEMBER")
                    require(member.isreg() and relative not in source,
                            "CPYTHON_SOURCE_MEMBER_INVALID")
                    extracted = archive.extractfile(member)
                    require(extracted is not None, "CPYTHON_SOURCE_MEMBER_UNREADABLE")
                    raw = extracted.read(MAX_PURE_PYTHON_BYTES + 1)
                    require(len(raw) == member.size, "CPYTHON_SOURCE_MEMBER_SIZE_MISMATCH")
                    source[relative] = raw
                    continue
                if name.startswith(root_prefix):
                    relative = name[len(root_prefix):]
                    if relative in FROZEN_REGISTRY_SOURCE_CONTRACT:
                        require(member.isreg() and relative not in frozen_registry_sources,
                                "FROZEN_REGISTRY_SOURCE_MEMBER_INVALID")
                        extracted = archive.extractfile(member)
                        require(extracted is not None, "FROZEN_REGISTRY_SOURCE_UNREADABLE")
                        raw = extracted.read(MAX_PURE_PYTHON_BYTES + 1)
                        require(len(raw) == member.size,
                                "FROZEN_REGISTRY_SOURCE_SIZE_MISMATCH")
                        frozen_registry_sources[relative] = {
                            "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                        }
    except (OSError, EOFError, tarfile.TarError) as exc:
        raise VerificationError("CPYTHON_SOURCE_ARCHIVE_READ_FAILED") from exc
    require(bool(source), "CPYTHON_SOURCE_STDLIB_EMPTY")
    require(frozen_registry_sources == FROZEN_REGISTRY_SOURCE_CONTRACT,
            "FROZEN_REGISTRY_SOURCE_IDENTITY_MISMATCH")
    identities = {
        name: {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
        for name, raw in source.items()
    }
    return source, {
        "archive_name": CPYTHON_SOURCE_NAME,
        "archive_bytes": CPYTHON_SOURCE_BYTES,
        "archive_sha256": CPYTHON_SOURCE_SHA256,
        "archive_url": "https://www.python.org/ftp/python/3.12.14/Python-3.12.14.tar.xz",
        "archive_accessed_utc_date": "2026-09-18",
        "member_count": member_count,
        "expanded_bytes": expanded_bytes,
        "stdlib_python_file_count": len(identities),
        "stdlib_python_aggregate_sha256": _identity_aggregate(identities),
        "frozen_registry_sources": frozen_registry_sources,
    }


def _loaded_native_runtime() -> dict[str, Any]:
    require(platform.system() == "Linux" and platform.machine() == "x86_64",
            "SUPPORTED_LINUX_X86_64_RUNTIME_REQUIRED")
    executable = Path(sys.executable).resolve(strict=True)
    try:
        rows = Path("/proc/self/maps").read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as exc:
        raise VerificationError("LOADED_RUNTIME_MAP_UNAVAILABLE") from exc
    loaded: set[Path] = {executable}
    for row in rows:
        fields = row.split(maxsplit=5)
        if len(fields) != 6 or not fields[5].startswith("/"):
            continue
        raw = fields[5]
        require(not raw.endswith(" (deleted)"), "DELETED_LOADED_RUNTIME_OBJECT_REJECTED")
        path = Path(raw)
        if path.name.endswith(".so") or ".so." in path.name:
            loaded.add(path.resolve(strict=True))
    identities = {str(path): _regular_identity(path) for path in sorted(loaded, key=str)}
    shared = {
        path: item for path, item in identities.items()
        if Path(path).name.endswith(".so") or ".so." in Path(path).name
    }
    require(bool(shared), "LOADED_SHARED_RUNTIME_REQUIRED")
    return {
        "python_executable": str(executable),
        "python_executable_bytes": identities[str(executable)]["bytes"],
        "python_executable_sha256": identities[str(executable)]["sha256"],
        "loaded_runtime_objects": identities,
        "loaded_runtime_object_count": len(identities),
        "loaded_runtime_aggregate_sha256": _identity_aggregate(identities),
        "loaded_shared_objects": shared,
        "loaded_shared_object_count": len(shared),
        "python_cache_tag": sys.implementation.cache_tag,
    }


def _bootstrap_evidence(repo: Path) -> tuple[
    dict[str, dict[str, Any]], dict[str, frozenset[str]],
    dict[str, dict[str, Any]], dict[str, Any],
]:
    baseline = getattr(sys, "_project_om_source_baseline", None)
    records = getattr(sys, "_project_om_executed_source_records", None)
    startup = getattr(sys, "_project_om_startup_source_baseline", None)
    bootstrap = getattr(sys, "_project_om_trusted_bootstrap", None)
    require(type(baseline) is dict and set(baseline) == RUNTIME_POLICY_PATHS,
            "TRUSTED_BOOTSTRAP_BASELINE_REQUIRED")
    require(type(records) is dict and type(startup) is dict and type(bootstrap) is dict,
            "TRUSTED_BOOTSTRAP_EVIDENCE_REQUIRED")
    normalized: dict[str, dict[str, Any]] = {}
    for relative in sorted(RUNTIME_POLICY_PATHS):
        current = _regular_identity(repo / relative)
        require(baseline.get(relative) == current, "BOOTSTRAP_SOURCE_CHANGED_AFTER_SNAPSHOT")
        normalized[relative] = current
    bootstrap_path = Path(str(bootstrap.get("path", ""))).resolve(strict=True)
    require(bootstrap_path == (AUDIT_ROOT / "trusted-bootstrap.py").resolve(strict=True),
            "TRUSTED_BOOTSTRAP_PATH_MISMATCH")
    current_bootstrap = {"path": str(bootstrap_path), **_regular_identity(bootstrap_path)}
    require(bootstrap == current_bootstrap, "TRUSTED_BOOTSTRAP_CHANGED_DURING_AUDIT")
    executed: dict[str, frozenset[str]] = {}
    total = 0
    for filename, values in records.items():
        require(type(filename) is str and type(values) is list,
                "EXECUTED_SOURCE_RECORD_SCHEMA_INVALID")
        hashes: set[str] = set()
        for raw in values:
            require(type(raw) is bytes and len(raw) <= 4 * 1024 * 1024,
                    "EXECUTED_SOURCE_RECORD_SCHEMA_INVALID")
            total += len(raw)
            require(total <= MAX_PURE_PYTHON_BYTES, "EXECUTED_SOURCE_RECORD_BUDGET_EXCEEDED")
            hashes.add(hashlib.sha256(raw).hexdigest())
        executed[str(Path(filename).resolve(strict=False))] = frozenset(hashes)
    normalized_startup: dict[str, dict[str, Any]] = {}
    for path_value, expected in startup.items():
        require(type(path_value) is str and type(expected) is dict,
                "STARTUP_SOURCE_BASELINE_SCHEMA_INVALID")
        path = Path(path_value).resolve(strict=True)
        current = _regular_identity(path)
        require(expected == current, "STARTUP_SOURCE_CHANGED_AFTER_SNAPSHOT")
        normalized_startup[str(path)] = current
    return normalized, executed, normalized_startup, current_bootstrap


def _canonical_source_loader(module_name: str, module: object, resolved: Path) -> str:
    spec = getattr(module, "__spec__", None)
    loader = getattr(spec, "loader", None)
    require(type(loader) is importlib.machinery.SourceFileLoader,
            "CANONICAL_SOURCE_FILE_LOADER_REQUIRED")
    canonical_name = getattr(module, "__name__", None)
    require(type(canonical_name) is str and sys.modules.get(canonical_name) is module,
            "SOURCE_MODULE_CANONICAL_NAME_MISMATCH")
    require(
        getattr(module, "__loader__", None) is loader
        and getattr(spec, "name", None) == canonical_name
        and getattr(loader, "name", None) == canonical_name
        and Path(getattr(loader, "path", "")).resolve(strict=True) == resolved
        and getattr(spec, "origin", None) == str(resolved)
        and getattr(module, "__file__", None) == str(resolved),
        "SOURCE_LOADER_ORIGIN_RELATIONSHIP_MISMATCH",
    )
    return type(loader).__name__


def validate_renamed_frozen_module_inventory_contract(value: Any) -> list[dict[str, Any]]:
    require(type(value) is list, "RENAMED_FROZEN_INVENTORY_LIST_REQUIRED")
    expected = [dict(item) for item in RENAMED_FROZEN_MODULE_INVENTORY_CONTRACT]
    require(len(value) == len(expected), "RENAMED_FROZEN_INVENTORY_COUNT_MISMATCH")
    keys: list[str] = []
    for index, (actual, contract) in enumerate(zip(value, expected, strict=True)):
        exact_keys(actual, set(contract), f"RENAMED_FROZEN_ENTRY_{index}")
        keys.append(str(actual.get("registry_key")))
        require(actual == contract, f"RENAMED_FROZEN_ENTRY_{index}_MISMATCH")
    require(keys == sorted(keys) and len(keys) == len(set(keys)),
            "RENAMED_FROZEN_INVENTORY_ORDER_OR_DUPLICATE")
    return expected


def _canonical_code_value(
    value: Any, owner_qualname: str, constant_index: int, normalization: str,
) -> list[Any]:
    if normalization == DEEPFREEZE_SOURCE_FROM_CACHE_NORMALIZATION:
        if owner_qualname == "source_from_cache" and constant_index == 7:
            require(
                (type(value) is frozenset and value == frozenset({2, 3}))
                or (type(value) is tuple and value == (2, 3)),
                "DEEPFREEZE_SOURCE_FROM_CACHE_TRANSFORMATION_MISMATCH",
            )
            return ["deepfreeze_source_from_cache_frozenset", [["int", "2"], ["int", "3"]]]
    if type(value) is types.CodeType:
        return ["code", _canonical_code_graph(value, normalization)]
    if type(value) is tuple:
        return [
            "tuple",
            [_canonical_code_value(item, owner_qualname, -1, normalization) for item in value],
        ]
    if type(value) is frozenset:
        items = [_canonical_code_value(item, owner_qualname, -1, normalization) for item in value]
        items.sort(key=lambda item: json.dumps(item, sort_keys=True, separators=(",", ":")))
        return ["frozenset", items]
    if type(value) is bytes:
        return ["bytes", value.hex()]
    if type(value) is str:
        return ["str", value]
    if value is None:
        return ["none"]
    if value is Ellipsis:
        return ["ellipsis"]
    if type(value) is bool:
        return ["bool", value]
    if type(value) is int:
        return ["int", str(value)]
    if type(value) is float:
        return ["float", value.hex()]
    if type(value) is complex:
        return ["complex", value.real.hex(), value.imag.hex()]
    raise VerificationError("RENAMED_FROZEN_UNSUPPORTED_CODE_CONSTANT:" + type(value).__name__)


def _canonical_code_graph(code: types.CodeType, normalization: str = "NONE") -> dict[str, Any]:
    require(type(code) is types.CodeType, "RENAMED_FROZEN_CODE_OBJECT_REQUIRED")
    require(normalization in {"NONE", DEEPFREEZE_SOURCE_FROM_CACHE_NORMALIZATION},
            "RENAMED_FROZEN_UNKNOWN_GRAPH_NORMALIZATION")
    return {
        "argcount": code.co_argcount,
        "posonlyargcount": code.co_posonlyargcount,
        "kwonlyargcount": code.co_kwonlyargcount,
        "nlocals": code.co_nlocals,
        "stacksize": code.co_stacksize,
        "flags": code.co_flags,
        "code": code.co_code.hex(),
        "consts": [
            _canonical_code_value(value, code.co_qualname, index, normalization)
            for index, value in enumerate(code.co_consts)
        ],
        "names": list(code.co_names),
        "varnames": list(code.co_varnames),
        "firstlineno": code.co_firstlineno,
        "linetable": code.co_linetable.hex(),
        "exceptiontable": code.co_exceptiontable.hex(),
        "freevars": list(code.co_freevars),
        "cellvars": list(code.co_cellvars),
        "name": code.co_name,
        "qualname": code.co_qualname,
    }


def _code_graph_fingerprint(
    code: types.CodeType, normalization: str = "NONE",
) -> tuple[bytes, str]:
    encoded = (
        json.dumps(
            _canonical_code_graph(code, normalization),
            sort_keys=True,
            separators=(",", ":"),
        )
        + "\n"
    ).encode("utf-8")
    return encoded, hashlib.sha256(encoded).hexdigest()


def _validate_renamed_frozen_module_entry(
    module_name: str,
    module: types.ModuleType,
    source: Mapping[str, bytes],
    stdlib_root: Path,
) -> dict[str, Any]:
    by_key = {
        str(item["registry_key"]): item
        for item in RENAMED_FROZEN_MODULE_INVENTORY_CONTRACT
    }
    expected = by_key.get(module_name)
    require(expected is not None, "UNDECLARED_MODULE_ALIAS:" + module_name)
    require(getattr(module, "__name__", None) == expected["object_name"],
            "RENAMED_FROZEN_OBJECT_NAME_MISMATCH")
    spec = getattr(module, "__spec__", None)
    require(
        spec is not None
        and getattr(spec, "name", None) == expected["frozen_spec_name"]
        and getattr(spec, "origin", None) == expected["frozen_origin"]
        and getattr(spec, "loader", None) is importlib.machinery.FrozenImporter
        and getattr(module, "__loader__", None) is importlib.machinery.FrozenImporter,
        "RENAMED_FROZEN_SPEC_OR_LOADER_MISMATCH",
    )
    owner_key = str(expected["owner_registry_key"])
    owner = sys.modules.get(owner_key)
    require(isinstance(owner, types.ModuleType), "RENAMED_FROZEN_OWNER_MISSING")
    relation = str(expected["object_relation"])
    require(
        (relation == "SAME_OBJECT" and owner is module)
        or (relation == "DISTINCT_OBJECT" and owner is not module),
        "RENAMED_FROZEN_OWNER_RELATIONSHIP_MISMATCH",
    )
    owner_spec = getattr(owner, "__spec__", None)
    owner_loader = getattr(owner_spec, "loader", None)
    module_source_path = str(expected["module_source_path"])
    owner_source_path = str(expected["owner_source_path"])
    module_path = (stdlib_root / module_source_path).resolve(strict=True)
    owner_path = (stdlib_root / owner_source_path).resolve(strict=True)
    require(getattr(module, "__file__", None) == str(module_path),
            "RENAMED_FROZEN_MODULE_SOURCE_PATH_MISMATCH")
    if relation == "DISTINCT_OBJECT":
        require(
            getattr(owner, "__name__", None) == owner_key
            and getattr(owner, "__file__", None) == str(owner_path)
            and owner_spec is not None
            and getattr(owner_spec, "name", None) == expected["owner_spec_name"]
            and getattr(owner_spec, "origin", None) == str(owner_path)
            and type(owner_loader) is importlib.machinery.SourceFileLoader
            and getattr(owner, "__loader__", None) is owner_loader
            and getattr(owner_loader, "name", None) == owner_key
            and Path(getattr(owner_loader, "path", "")).resolve(strict=True) == owner_path,
            "RENAMED_FROZEN_OWNER_SOURCE_IDENTITY_MISMATCH",
        )
        owner_origin = "SOURCE_FILE"
        owner_loader_name = type(owner_loader).__name__
    else:
        require(
            owner_spec is spec
            and owner_loader is importlib.machinery.FrozenImporter
            and getattr(owner, "__loader__", None) is importlib.machinery.FrozenImporter
            and getattr(owner, "__file__", None) == str(owner_path)
            and getattr(owner_spec, "name", None) == expected["owner_spec_name"]
            and getattr(owner_spec, "origin", None) == expected["owner_origin"],
            "RENAMED_FROZEN_SAME_OBJECT_OWNER_IDENTITY_MISMATCH",
        )
        owner_origin = str(owner_spec.origin)
        owner_loader_name = importlib.machinery.FrozenImporter.__name__
    module_raw = source.get(module_source_path)
    owner_raw = source.get(owner_source_path)
    require(type(module_raw) is bytes and type(owner_raw) is bytes,
            "RENAMED_FROZEN_ARCHIVE_SOURCE_MISSING")
    module_identity = {"bytes": len(module_raw), "sha256": hashlib.sha256(module_raw).hexdigest()}
    owner_identity = {"bytes": len(owner_raw), "sha256": hashlib.sha256(owner_raw).hexdigest()}
    require(
        module_identity == {
            "bytes": expected["module_source_bytes"],
            "sha256": expected["module_source_sha256"],
        }
        and owner_identity == {
            "bytes": expected["owner_source_bytes"],
            "sha256": expected["owner_source_sha256"],
        },
        "RENAMED_FROZEN_ARCHIVE_SOURCE_IDENTITY_MISMATCH",
    )
    require(_regular_identity(module_path) == module_identity
            and _regular_identity(owner_path) == owner_identity,
            "RENAMED_FROZEN_INSTALLED_SOURCE_IDENTITY_MISMATCH")
    frozen_code = importlib.machinery.FrozenImporter.get_code(module_name)
    require(type(frozen_code) is types.CodeType, "RENAMED_FROZEN_CODE_OBJECT_REQUIRED")
    archive_code = compile(
        module_raw,
        CPYTHON_SOURCE_NAME + "!Lib/" + module_source_path,
        "exec",
        dont_inherit=True,
        optimize=-1,
    )
    normalization = str(expected["source_graph_normalization"])
    frozen_graph, frozen_fingerprint = _code_graph_fingerprint(frozen_code, normalization)
    archive_graph, archive_fingerprint = _code_graph_fingerprint(archive_code, normalization)
    require(
        frozen_graph == archive_graph
        and frozen_fingerprint == archive_fingerprint
        and frozen_fingerprint == expected["code_graph_sha256"],
        "RENAMED_FROZEN_CODE_GRAPH_MISMATCH",
    )
    observed = {
        "registry_key": module_name,
        "object_name": str(module.__name__), "owner_registry_key": owner_key,
        "object_relation": relation,
        "frozen_spec_name": str(spec.name),
        "frozen_origin": str(spec.origin),
        "frozen_loader": importlib.machinery.FrozenImporter.__name__,
        "module_source_path": module_source_path,
        "module_source_bytes": module_identity["bytes"],
        "module_source_sha256": module_identity["sha256"],
        "owner_spec_name": str(owner_spec.name),
        "owner_origin": owner_origin, "owner_loader": owner_loader_name,
        "owner_source_path": owner_source_path,
        "owner_source_bytes": owner_identity["bytes"],
        "owner_source_sha256": owner_identity["sha256"],
        "source_graph_normalization": normalization,
        "code_graph_sha256": frozen_fingerprint,
    }
    validate_renamed_frozen_module_inventory_contract([observed] if len(by_key) == 1 else [
        dict(item) if item["registry_key"] != module_name else observed
        for item in RENAMED_FROZEN_MODULE_INVENTORY_CONTRACT
    ])
    return observed


def _validate_pre_verifier_renamed_frozen_snapshot(
    inventory: list[dict[str, Any]],
) -> None:
    baseline = getattr(sys, "_project_om_renamed_frozen_preload", None)
    require(type(baseline) is dict and tuple(sorted(baseline)) == RENAMED_FROZEN_MODULE_KEYS,
            "PRE_VERIFIER_RENAMED_FROZEN_INVENTORY_REQUIRED")
    by_key = {str(item["registry_key"]): item for item in inventory}
    for registry_key in RENAMED_FROZEN_MODULE_KEYS:
        snapshot = baseline.get(registry_key)
        require(type(snapshot) is dict and set(snapshot) == {
            "module", "owner", "spec", "loader", "frozen_code_sha256",
        }, "PRE_VERIFIER_RENAMED_FROZEN_SNAPSHOT_SCHEMA_INVALID")
        module = sys.modules.get(registry_key)
        owner = sys.modules.get(str(by_key[registry_key]["owner_registry_key"]))
        spec = getattr(module, "__spec__", None)
        code = importlib.machinery.FrozenImporter.get_code(registry_key)
        require(type(code) is types.CodeType,
                "PRE_POST_RENAMED_FROZEN_CODE_OBJECT_MISSING")
        code_sha256 = hashlib.sha256(marshal.dumps(code)).hexdigest()
        require(
            snapshot["module"] is module
            and snapshot["owner"] is owner
            and snapshot["spec"] is spec
            and snapshot["loader"] is getattr(spec, "loader", None)
            and snapshot["frozen_code_sha256"] == code_sha256,
            "PRE_POST_RENAMED_FROZEN_INVENTORY_MISMATCH:" + registry_key,
        )


def _pure_python_runtime(
    repo: Path,
    candidate: str,
    native: Mapping[str, Any],
) -> dict[str, Any]:
    source, source_receipt = _load_cpython_source_index()
    baseline, executed, startup, bootstrap = _bootstrap_evidence(repo)
    stdlib_root = Path(os.__file__).resolve(strict=True).parent
    inventories: dict[str, dict[str, Any]] = {}
    non_module_aliases: dict[str, str] = {}
    renamed_frozen_inventory: list[dict[str, Any]] = []
    frozen: dict[str, str] = {}
    namespaces: dict[str, list[str]] = {}
    total = 0
    candidate_paths = {item["path"]: item for item in recursive_tree(repo, candidate)}
    for module_name, module in sorted(sys.modules.items()):
        if module is None:
            continue
        if not isinstance(module, types.ModuleType):
            owner = sys.modules.get("typing")
            suffix = module_name.removeprefix("typing.")
            require(
                module_name in {"typing.io", "typing.re"}
                and isinstance(owner, types.ModuleType)
                and getattr(owner, suffix, None) is module
                and getattr(module, "__module__", None) == "typing",
                "NON_MODULE_SYS_MODULES_ENTRY_REJECTED",
            )
            non_module_aliases[module_name] = "typing.py#" + suffix
            continue
        canonical_name = getattr(module, "__name__", module_name)
        if module_name != canonical_name:
            require(module_name in RENAMED_FROZEN_MODULE_KEYS,
                    "EXTRA_RENAMED_FROZEN_MODULE_ENTRY:" + module_name)
            renamed_frozen_inventory.append(_validate_renamed_frozen_module_entry(
                module_name, module, source, stdlib_root
            ))
            continue
        spec = getattr(module, "__spec__", None)
        origin = getattr(spec, "origin", None)
        if origin in {"built-in", "frozen"}:
            frozen[module_name] = str(origin)
            continue
        file_value = getattr(module, "__file__", None)
        if file_value is None:
            loader = getattr(spec, "loader", None)
            locations = getattr(spec, "submodule_search_locations", None)
            require(
                spec is not None and type(loader) is importlib.machinery.NamespaceLoader
                and getattr(module, "__loader__", None) is loader and locations is not None,
                "NO_FILE_CODE_BEARING_MODULE_REJECTED:" + module_name,
            )
            allowed = {"__name__", "__doc__", "__package__", "__loader__", "__spec__",
                       "__path__", "__file__", "__builtins__"}
            require(all(key in allowed or isinstance(value, types.ModuleType)
                        for key, value in vars(module).items()),
                    "NAMESPACE_MODULE_NOT_INERT")
            namespaces[module_name] = sorted(str(Path(x).resolve(strict=True)) for x in locations)
            continue
        require(type(file_value) is str and not file_value.endswith(".pyc"),
                "PURE_PYTHON_BYTECODE_ORIGIN_REJECTED")
        resolved = Path(file_value).resolve(strict=True)
        if not file_value.endswith(".py"):
            loader = getattr(spec, "loader", None)
            require(
                spec is not None and type(loader) is importlib.machinery.ExtensionFileLoader
                and getattr(module, "__loader__", None) is loader
                and getattr(spec, "name", None) == module_name
                and getattr(loader, "name", None) == module_name
                and Path(getattr(loader, "path", "")).resolve(strict=True) == resolved
                and Path(str(origin)).resolve(strict=True) == resolved
                and str(resolved) in native["loaded_runtime_objects"],
                "CANONICAL_EXTENSION_LOADER_REQUIRED",
            )
            continue
        if resolved == Path(str(bootstrap["path"])):
            loader = getattr(module, "__loader__", None)
            require(module_name == "__main__" and
                    type(loader) is importlib.machinery.SourceFileLoader,
                    "TRUSTED_BOOTSTRAP_LOADER_MISMATCH")
            identity = _regular_identity(resolved)
            category = "trusted_workflow_bootstrap"
            evidence = ".github/workflows/phase1-integration-mode-verification.yml#trusted-bootstrap"
            relative = resolved.name
            loader_name = type(loader).__name__
        else:
            loader_name = _canonical_source_loader(module_name, module, resolved)
            try:
                repo_relative = resolved.relative_to(repo).as_posix()
            except ValueError:
                repo_relative = None
            try:
                stdlib_relative = resolved.relative_to(stdlib_root).as_posix()
            except ValueError:
                stdlib_relative = None
            if repo_relative is not None:
                require(repo_relative in RUNTIME_POLICY_PATHS,
                        "UNREVIEWED_POLICY_PYTHON_MODULE_LOADED")
                actual = _regular_identity(resolved)
                entry = candidate_paths.get(repo_relative)
                require(entry is not None and entry["size"] == actual["bytes"]
                        and entry["blob"] == git_blob(resolved.read_bytes()),
                        "POLICY_RUNTIME_SOURCE_IDENTITY_MISMATCH")
                identity = actual
                category = "reviewed_candidate_policy"
                evidence = repo_relative
                relative = repo_relative
            elif stdlib_relative is not None:
                expected_raw = source.get(stdlib_relative)
                require(expected_raw is not None, "CPYTHON_SOURCE_MEMBER_MISSING")
                identity = _regular_identity(resolved)
                require(identity == {
                    "bytes": len(expected_raw),
                    "sha256": hashlib.sha256(expected_raw).hexdigest(),
                }, "CPYTHON_STDLIB_SOURCE_MISMATCH")
                category = "psf_cpython_source_archive"
                evidence = CPYTHON_SOURCE_NAME + "!Lib/" + stdlib_relative
                relative = stdlib_relative
            else:
                raise VerificationError("PURE_PYTHON_RUNTIME_ROOT_ESCAPE")
            require(
                executed.get(str(resolved)) == frozenset({str(identity["sha256"])})
                or startup.get(str(resolved)) == identity,
                "EXECUTED_SOURCE_BYTES_MISMATCH:" + module_name,
            )
        total += int(identity["bytes"])
        require(len(inventories) < MAX_PURE_PYTHON_MODULES,
                "PURE_PYTHON_MODULE_COUNT_BUDGET_EXCEEDED")
        require(total <= MAX_PURE_PYTHON_BYTES, "PURE_PYTHON_MODULE_BYTE_BUDGET_EXCEEDED")
        inventories[module_name] = {
            "category": category, "relative_path": relative,
            "bytes": identity["bytes"], "sha256": identity["sha256"],
            "independent_evidence_path": evidence, "loader": loader_name,
        }
    renamed_frozen_inventory.sort(key=lambda item: str(item["registry_key"]))
    renamed_frozen_inventory = validate_renamed_frozen_module_inventory_contract(
        renamed_frozen_inventory
    )
    _validate_pre_verifier_renamed_frozen_snapshot(renamed_frozen_inventory)
    return {
        **source_receipt,
        "installed_stdlib_root": str(stdlib_root),
        "loaded_pure_python_modules": inventories,
        "loaded_pure_python_module_count": len(inventories),
        "loaded_pure_python_total_bytes": total,
        "loaded_pure_python_aggregate_sha256": _identity_aggregate(inventories),
        "non_module_compatibility_aliases": non_module_aliases,
        "renamed_frozen_module_inventory": renamed_frozen_inventory,
        "pre_post_renamed_frozen_inventory_match": True,
        "frozen_or_builtin_modules": frozen,
        "inert_namespace_modules": namespaces,
        "bootstrap_source_baseline": baseline,
        "trusted_startup_source_baseline": startup,
        "trusted_bootstrap": bootstrap,
        "pre_post_source_match": True,
        "unknown_or_no_file_modules_fail_closed": True,
    }


def inspect_runtime_closure(repo: Path, candidate: str) -> dict[str, Any]:
    require(platform.python_implementation() == "CPython"
            and platform.python_version() == "3.12.14",
            "EXACT_CPYTHON_RUNTIME_VERSION_REQUIRED")
    expected_cache = RUNTIME_PYCACHE_ROOT.resolve(strict=False)
    actual_cache = Path(sys.pycache_prefix).resolve(strict=False) if sys.pycache_prefix else None
    require(sys.flags.isolated == 1 and sys.flags.no_site == 1
            and sys.dont_write_bytecode and actual_cache == expected_cache,
            "ISOLATED_NO_SITE_NO_BYTECODE_PYTHON_REQUIRED")
    native = _loaded_native_runtime()
    pure = _pure_python_runtime(repo, candidate, native)
    return {
        "python_implementation": platform.python_implementation(),
        "python_version": platform.python_version(),
        "python_isolated": True,
        "python_no_site": True,
        "python_no_bytecode": True,
        "platform_system": platform.system(),
        "platform_machine": platform.machine(),
        **native,
        "pure_python_runtime": pure,
    }


def authoritative_run_provenance() -> dict[str, str]:
    return {
        "classification": "INFORMATIONAL_ENVIRONMENT_EXCLUDED",
        "authority": "NONE",
        "reason": "CALLER_CONTROLLED_GITHUB_ENVIRONMENT_IS_NOT_EXTERNAL_EVIDENCE",
    }



def verify(repo: Path, contract_path: Path, candidate: str) -> dict[str, Any]:
    repo = repo.resolve(strict=True)
    with stable_git_directory(repo) as git_directory_binding:
        return _verify_bound_repository(
            repo, contract_path, candidate, git_directory_binding
        )


def _verify_bound_repository(
    repo: Path,
    contract_path: Path,
    candidate: str,
    git_directory_binding: StableGitDirectory,
) -> dict[str, Any]:
    git_directory_binding.assert_snapshot_unchanged()
    git_object_graph_controls = validate_git_object_graph_controls(repo)
    commit_cache: dict[str, tuple[str, tuple[str, ...]]] = {}
    path_cache: dict[tuple[str, str], dict[str, Any] | None] = {}
    checkpoint_index = CheckpointPrefixIndex(repo)
    raw_contract = contract_path.read_bytes()
    contract = strict_json(raw_contract)
    validate_contract_shape(contract)
    git_directory_binding.bind_canonical_operations_ref(
        contract["operations_history_anchor"]
    )

    candidate_tree, candidate_parents = commit_identity(repo, candidate)
    base = contract["candidate_base"]
    base_tree, base_parents = commit_identity(repo, base["commit"])
    require(base_tree == base["tree"], "BASE_TREE_MISMATCH")
    for parent in base["required_parents"]:
        require(object_type(repo, parent) == "commit", "BASE_PARENT_OBJECT_REQUIRED")
    require(base["required_parents"] == [base["commit"]],
            "CANDIDATE_BASE_PARENT_LINK_MISMATCH")
    require(type(base_parents) is list, "BASE_PARENT_RESOLUTION_FAILED")
    require(candidate_parents == base["required_parents"], "CANDIDATE_PARENT_MISMATCH")

    scoped_records = contract["negative_evidence"] + contract["bounded_approvals"]
    canonical_operations_chain = validate_operations_history_chain(
        repo,
        contract["operations_history_anchor"],
        [item["operations_commit"] for item in scoped_records],
        commit_cache=commit_cache,
    )
    canonical_operations_set = set(canonical_operations_chain)
    (checkpoint_commits, checkpoint_parents, checkpoint_root_trees,
     checkpoint_ancestry_receipt) = collect_complete_ancestry_for_checkpoint_index(
        repo,
        contract["operations_history_anchor"]["commit"],
        commit_cache=commit_cache,
    )
    checkpoint_index.prime(
        checkpoint_commits,
        checkpoint_parents,
        checkpoint_ancestry_receipt,
        root_tree_by_commit=checkpoint_root_trees,
        prefix_boundary_claim=contract["checkpoint_prefix_introduction_boundary"],
    )
    derived_checkpoint_ledger = derive_operations_checkpoint_ledger(
        repo,
        contract["operations_history_anchor"]["commit"],
        contract["operations_history_anchor"]["record_completeness_through_cycle"],
        commit_cache=commit_cache,
        path_cache=path_cache,
        checkpoint_index=checkpoint_index,
    )
    derived_bijection = validate_derived_checkpoint_bijection(
        derived_checkpoint_ledger["records"],
        contract["negative_evidence"],
        contract["bounded_approvals"],
    )
    scoped_evidence = {
        "negative_evidence": validate_scoped_evidence_provenance(
            repo, contract["negative_evidence"], "NEGATIVE_EVIDENCE",
            canonical_operations_set,
            commit_cache=commit_cache, path_cache=path_cache,
            checkpoint_index=checkpoint_index,
        ),
        "bounded_approvals": validate_scoped_evidence_provenance(
            repo, contract["bounded_approvals"], "BOUNDED_APPROVAL",
            canonical_operations_set,
            commit_cache=commit_cache, path_cache=path_cache,
            checkpoint_index=checkpoint_index,
        ),
    }

    changed_raw = run_git(repo, "diff-tree", "--no-commit-id", "--name-status", "-r", candidate_parents[0], candidate)
    changed: list[str] = []
    for line in changed_raw.decode("utf-8", "strict").splitlines():
        status, path = line.split("\t", 1)
        require(status == "A", f"NON_ADDITIVE_CHANGE:{status}:{path}")
        changed.append(path)
    require(sorted(changed) == contract["scope"]["declared_additions"], "DECLARED_DIFF_MISMATCH")

    manifest_results: dict[str, Any] = {}
    for name in sorted(contract["frozen_revisions"]):
        revision = contract["frozen_revisions"][name]
        commit = revision["commit"]
        tree, parents = commit_identity(repo, commit)
        require(tree == revision["tree"], f"REVISION_TREE_MISMATCH:{name}")
        require(parents == revision["parents"], f"REVISION_PARENT_MISMATCH:{name}")
        metadata = revision["manifest"]
        path = safe_path(metadata["path"], f"MANIFEST:{name}")
        raw = (repo / path).read_bytes()
        require(len(raw) == metadata["bytes"], f"MANIFEST_BYTES_MISMATCH:{name}")
        require(hashlib.sha256(raw).hexdigest() == metadata["sha256"], f"MANIFEST_SHA256_MISMATCH:{name}")
        require(git_blob(raw) == metadata["git_blob_sha1"], f"MANIFEST_BLOB_MISMATCH:{name}")
        entries = strict_json(raw)
        require(type(entries) is list and len(entries) == metadata["blob_count"], f"MANIFEST_COUNT_MISMATCH:{name}")
        for index, entry in enumerate(entries):
            validate_identity_claim_shape(
                entry,
                f"MANIFEST_ENTRY:{name}:{index}",
                allow_zero_size=True,
            )
        canonical = (json.dumps(entries, ensure_ascii=True, separators=(",", ":")) + "\n").encode("ascii")
        require(raw == canonical, f"MANIFEST_NONCANONICAL:{name}")
        require(entries == recursive_tree(repo, commit), f"REPOSITORY_MANIFEST_MISMATCH:{name}")
        manifest_results[name] = {
            "commit": commit, "tree": tree, "parents": parents,
            "manifest_blob": metadata["git_blob_sha1"], "blob_count": len(entries),
        }

    verifier = validate_identity(repo, candidate, contract["integration_verifier"]["identity"], "INTEGRATION_VERIFIER")
    workflow = validate_identity(repo, candidate, contract["workflow"]["identity"], "WORKFLOW")
    require(contract["integration_verifier"]["revision_binding"] == "RUNTIME_EXACT_CANDIDATE_HEAD", "VERIFIER_REVISION_UNBOUND")
    require(contract["integration_verifier"]["execution"] == "MUST_EXIT_ZERO_AND_EMIT_RECEIPT", "VERIFIER_EXECUTION_UNBOUND")
    require(contract["integration_verifier"]["receipt_schema"] == "project-om-phase1-integration-verification-receipt/v2", "RECEIPT_SCHEMA_UNBOUND")

    direct = contract["topology_options"]["direct_ref"]
    merge = contract["topology_options"]["two_parent_merge"]
    require(direct["required_head_commit"] == contract["frozen_revisions"]["pr122"]["commit"], "DIRECT_REF_LINK_MISMATCH")
    require(direct["required_head_tree"] == contract["frozen_revisions"]["pr122"]["tree"], "DIRECT_REF_TREE_MISMATCH")
    require(merge["required_ordered_parents"] == [
        contract["frozen_revisions"]["pr3"]["commit"],
        contract["frozen_revisions"]["pr122"]["commit"],
    ], "MERGE_PARENT_LINK_MISMATCH")
    require(merge["required_result_tree"] == contract["frozen_revisions"]["pr122"]["tree"], "MERGE_TREE_LINK_MISMATCH")

    executable = Path(sys.executable).resolve(strict=True)
    executable_raw = executable.read_bytes()
    git_directory_binding.assert_snapshot_unchanged()
    git_object_graph_controls["git_directory_identity"]["snapshot_work_budget"] = (
        git_directory_binding.snapshot_budget.receipt()
    )
    receipt = {
        "schema": "project-om-phase1-integration-verification-receipt/v2",
        "decision": "REJECT_PENDING_INDEPENDENT_REVIEW",
        "authority": "NON_AUTHENTICATING",
        "candidate": {"commit": candidate, "tree": candidate_tree, "parents": candidate_parents},
        "subject_revisions": manifest_results,
        "operations_history": {
            "anchor": contract["operations_history_anchor"],
            "canonical_ref": (
                git_directory_binding.canonical_operations_ref_receipt()
            ),
            "validated_first_parent_prefix": canonical_operations_chain,
            "git_object_graph_controls": git_object_graph_controls,
            "derived_checkpoint_ledger": {
                **derived_bijection,
                "traversal": derived_checkpoint_ledger["traversal"],
                "records": derived_checkpoint_ledger["records"],
            },
            "checkpoint_prefix_index": checkpoint_index.receipt(),
        },
        "scoped_evidence": scoped_evidence,
        "verifier": verifier,
        "workflow": workflow,
        "runtime": inspect_runtime_closure(repo, candidate),
        "run_provenance": authoritative_run_provenance(),
        "checks": {
            "closed_schema": "PASS", "candidate_parent_and_diff": "PASS",
            "git_object_resolution": "PASS", "recursive_manifest_equality": "PASS",
            "verifier_and_workflow_binding": "PASS", "linked_all_zero_attack": "REJECTED",
            "unbound_verifier_attack": "REJECTED",
            "forged_environment_attack": "REJECTED_BY_EXCLUSION",
            "executed_runtime_closure": "PASS",
            "repository_scoped_evidence_provenance": "PASS",
            "canonical_operations_first_parent_lineage": "PASS",
            "git_object_graph_overrides": "REJECTED",
            "checkpoint_earliest_introduction": "PASS_BOUNDED_COMPLETE_ANCESTRY",
            "checkpoint_mode": "PASS_EXACT_100644",
            "operations_evidence_complete_through_cycle_225": "PASS_DERIVED_BIJECTION",
            "git_directory_identity_continuity": "PASS_PRIVATE_BOUNDED_SNAPSHOT",
            "git_metadata_child_continuity": "PASS_CLOSED_SNAPSHOT_IDENTITY",
            "checkpoint_prefix_membership_index": "PASS_BOUNDED_IMMUTABLE_PER_COMMIT",
            "legacy_prefix_baseline": "PASS_EXACT_BOUND_NON_SEMANTIC_PROJECTION",
            "checkpoint_container_baseline": (
                "PASS_EXACT_TRANSITIVE_BINDING_NON_SEMANTIC_NON_AUTHENTICATING"
            ),
        },
        "gates": contract["gates"],
    }
    git_directory_binding.assert_canonical_operations_ref_unchanged()
    git_directory_binding.assert_snapshot_unchanged()
    return receipt


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True, type=Path)
    parser.add_argument("--contract", required=True, type=Path)
    parser.add_argument("--candidate-head", required=True)
    parser.add_argument("--receipt", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        receipt = verify(args.repo, args.contract, args.candidate_head)
        encoded = (json.dumps(receipt, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
        args.receipt.parent.mkdir(parents=True, exist_ok=True)
        args.receipt.write_bytes(encoded)
        print(f"PASS_NON_AUTHENTICATING bytes={len(encoded)} sha256={hashlib.sha256(encoded).hexdigest()}")
        return 0
    except (OSError, subprocess.SubprocessError, VerificationError) as exc:
        print(f"REJECT:{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
