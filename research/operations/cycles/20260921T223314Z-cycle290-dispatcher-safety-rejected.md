# Cycle 290 — exact-revision dispatcher safety review rejected

- Cycle ID: `20260921T222958Z-cycle290-p1-i01-safety`
- Task: `P1-I01`
- Actual runtime: `/root/cycle290_dispatcher_safety_review`
- Actual role: `safety_ethics_governance::skeptic_red_team`
- Source: draft [PR #238](https://github.com/dev091/Project-Om/pull/238)
- Frozen head/tree: `f55d9710421b75e470f407005c1fc76c79470984` / `8fe4756fbba59eb8e9c89a5e3eb24c6bae4ac2cb`
- Verdict: **REJECT / NOT REVIEW-READY / NO DISPATCH**
- Scope: trigger semantics only

## Evidence

Exact remote blobs matched the implementation checkpoint. Independent reproduction:

- validator: PASS
- committed tests: `2/2` PASS
- compileall: PASS
- YAML schema/control read: PASS
- independent mutations: `19`
- correctly rejected: `12`
- false accepts: `7`
- false rejects: `0`

Repository run `35662054801` is genuine with `43/43` tests PASS, but the raw checkout log proves synthetic merge `304cda0a6e2523ea9ae8b12365469cd12bad8aa3`, not exact source head `f55d9710421b75e470f407005c1fc76c79470984`.

## Blocking findings

1. `workflow_dispatch` availability requires a default-branch file, but a dispatch can target any branch/tag. The workflow does not enforce default `main` ref/workflow SHA and its initial checkout follows the selected ref. Caller-selected workflow/validator bytes are therefore not bound to this reviewed head.
2. The substring validator falsely accepts commented-out HEAD, remote-head, credential-scrub and artifact checks; an authority command masked with `|| true`; job-level `packages: write`; and a dead/comment-only revision concurrency token.
3. Dirty post-status exits before checksum creation, so failure artifact checksum retention is not guaranteed.
4. The generic CI run must not be labeled exact-head evidence.

Detailed artifacts:

- [Independent review](../reviews/cycle290-p1-i01-safety/review.md)
- [Attack matrix](../reviews/cycle290-p1-i01-safety/attack-matrix.json)
- [Lifecycle result](../reviews/cycle290-p1-i01-safety/result.json)

## Continuity

PR #238 remains draft/unmerged and unchanged. No workflow dispatch, merge, source/PR edit, authority/readiness publication, permission change, deployment, external message, paid API, or physical work occurred.

Next ready task: fresh versioned dispatcher successor with enforced and recorded default-branch ref/workflow identity, semantic YAML/job/step/shell validation, the seven new regressions, checksum-first failure retention, and exact-head CI. Only then start a new independent review.

Phase 1 remains **IN_PROGRESS**. Source bodies remain `0/4`; Vishnu `NOT_GRANTED`; Mahesh `DIGITAL_ONLY`.
