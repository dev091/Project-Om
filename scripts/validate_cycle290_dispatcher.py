#!/usr/bin/env python3
"""Static fail-closed validator for the Cycle 290 exact-revision dispatcher."""

from __future__ import annotations

import re
import sys
from pathlib import Path


REQUIRED = (
    "workflow_dispatch:",
    "candidate_revision:",
    "required: true",
    "permissions:\n  contents: read",
    "group: cycle290-exact-revision-${{ inputs.candidate_revision }}",
    "cancel-in-progress: false",
    "timeout-minutes: 20",
    "persist-credentials: true",
    'CANDIDATE_REVISION: ${{ inputs.candidate_revision }}',
    '[[ "$CANDIDATE_REVISION" =~ ^[0-9a-f]{40}$ ]]',
    'git ls-remote --heads origin',
    'test "$resolved_head" = "$CANDIDATE_REVISION"',
    'git checkout --detach "$CANDIDATE_REVISION"',
    "git config --local --unset-all http.https://github.com/.extraheader",
    "refs/heads/om-research-operations:refs/remotes/origin/om-research-operations",
    "research/operations/readiness/by-revision/",
    "research/operations/authority-index/",
    "source_authority_record",
    "execution_workflow",
    "required_files",
    '"git", "merge-base", "--is-ancestor"',
    "github.event.pull_request.head.sha || github.sha",
    "python -m unittest tests.test_repository_trust",
    "python -m unittest tests.test_protected_evaluation",
    "python -m unittest tests.test_pna_contract",
    "python -m unittest tests.test_parallel_executor",
    "python -m unittest discover -s tests -p 'test_*.py' -v",
    "cmp --silent",
    "git status --porcelain=v1 --untracked-files=all",
    "checksums.sha256",
    "if: always()",
    "actions/upload-artifact@v4",
    "if-no-files-found: error",
    "retention-days: 90",
)

FORBIDDEN = (
    "pull_request_target:",
    "repository_dispatch:",
    "contents: write",
    "actions: write",
    "pull-requests: write",
    "id-token: write",
    "secrets.",
    "eval ",
    "git checkout ${{ inputs.candidate_revision }}",
    "git fetch origin ${{ inputs.candidate_revision }}",
)


def validate_text(text: str) -> list[str]:
    errors = [f"missing:{needle}" for needle in REQUIRED if needle not in text]
    errors.extend(f"forbidden:{needle}" for needle in FORBIDDEN if needle in text)
    if text.count("workflow_dispatch:") != 1:
        errors.append("workflow_dispatch-count")
    if not re.search(r"candidate_revision:\s*\n\s+description:.*\n\s+required: true", text):
        errors.append("candidate-revision-required")
    if not re.search(r"^permissions:\s*\n\s{2}contents: read\s*$", text, re.M):
        errors.append("permissions-not-exact")
    if re.search(r"^\s{2}(?!contents:)[a-z-]+:\s*(?:read|write)\s*$", text, re.M):
        errors.append("excess-permission")
    # Inputs are data. They may occur in env, concurrency, and action arguments,
    # but never directly in a shell run body.
    in_run = False
    run_indent = -1
    for line in text.splitlines():
        indent = len(line) - len(line.lstrip())
        if re.match(r"\s+run:\s*\|", line):
            in_run, run_indent = True, indent
            continue
        if in_run and line.strip() and indent <= run_indent:
            in_run = False
        if in_run and "${{ inputs.candidate_revision }}" in line:
            errors.append("unsafe-input-interpolation")
            break
    return errors


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(f"usage: {argv[0]} WORKFLOW", file=sys.stderr)
        return 2
    errors = validate_text(Path(argv[1]).read_text(encoding="utf-8"))
    if errors:
        print("dispatcher validation failed: " + ", ".join(errors), file=sys.stderr)
        return 1
    print("cycle290 exact-revision dispatcher contract PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
