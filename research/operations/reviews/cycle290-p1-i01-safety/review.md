# Cycle 290 P1-I01 independent dispatcher safety review

- Cycle ID: `20260921T222958Z-cycle290-p1-i01-safety`
- Task: `P1-I01` trigger-semantics and authority-bound dispatcher review
- Actual runtime: `/root/cycle290_dispatcher_safety_review`
- Actual role: `safety_ethics_governance::skeptic_red_team`
- Source: draft [PR #238](https://github.com/dev091/Project-Om/pull/238)
- Frozen commit: `f55d9710421b75e470f407005c1fc76c79470984`
- Frozen tree: `8fe4756fbba59eb8e9c89a5e3eb24c6bae4ac2cb`
- Base: `main` at `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Verdict: **REJECT**
- Scope: trigger semantics only; not scientific, Vishnu, Mahesh, integration, or Phase 1 acceptance

## Independence and provenance

The implementation specialist had finished before this review. This reviewer read the exact published blobs and did not edit PR #238 or coordinate conclusions with the implementation run.

Exact bytes independently matched the implementation checkpoint:

| Path | Git blob | SHA-256 | Bytes |
|---|---|---|---:|
| `.github/workflows/cycle290-exact-revision-dispatch.yml` | `2caba84bf7a02dbaf886b48ea1402a3fcead3574` | `2384944b49e00c759b139b78f9b5414d78806125f2de8903161545ef186b85f3` | 13,134 |
| `scripts/validate_cycle290_dispatcher.py` | `1ebfb6060f30bb482f64a997619b8d9ac425b060` | `d1dc1b028354f64baeec1e2fa577d2280069f76dac36647c1da50c88943d73e3` | 3,736 |
| `tests/test_cycle290_exact_revision_dispatcher.py` | `a9f3b4ec0520e09bd7cdcc1981b215495d525133` | `ea2da6ee0318976f2354fa23e49746a2a9379432b4da3d9856be47ae5dcbf1ac` | 2,049 |

The PR changes only these three new paths, so the previous reviewed integration workflow is not modified by PR #238.

## Reproduction

Executed on the exact reviewed bytes:

- `python scripts/validate_cycle290_dispatcher.py .github/workflows/cycle290-exact-revision-dispatch.yml`: PASS
- `python -m unittest tests.test_cycle290_exact_revision_dispatcher -v`: `2/2` PASS
- `python -m compileall -q scripts/validate_cycle290_dispatcher.py tests/test_cycle290_exact_revision_dispatcher.py`: PASS
- YAML `BaseLoader` parse: one required string input, top-level `contents: read`, one job, 20-minute timeout, non-cancelling revision-keyed concurrency: PASS

Repository [run 35662054801](https://github.com/dev091/Project-Om/actions/runs/35662054801), job `106539323441`, is genuine and reports `43/43` tests PASS. Its raw checkout log, however, shows it checked out synthetic PR merge `304cda0a6e2523ea9ae8b12365469cd12bad8aa3`, not the frozen source head. It therefore supports merge-context compatibility, not the checkpoint's exact-head CI claim.

## Adversarial matrix

A 19-case independent mutation matrix retained the implementation's 12 cases and added seven semantic evasions.

- Correctly rejected: `12/19`
- False accepts: `7/19`
- False rejects: `0`

False accepts:

1. Both exact-HEAD equality commands converted to comments.
2. Remote branch-head proof converted to a comment.
3. credential-scrub command converted to a comment.
4. job-level `packages: write` added.
5. authority Python command changed to `python - <<'PY' || true`.
6. `if-no-files-found: error` converted to a comment.
7. required revision-keyed concurrency left only in a comment while the active group became global.

The exact case ledger is in [attack-matrix.json](attack-matrix.json).

## Blocking findings

### RT-REF-001 — dispatched ref is not bound to reviewed default-branch bytes (critical)

The workflow correctly states that `workflow_dispatch` is unavailable until the file exists on the default branch. That is only the availability boundary, not a default-ref execution guarantee.

GitHub documents that a manual run uses the last commit on the selected `GITHUB_REF`, that the ref may be a branch or tag, and that API/CLI dispatch can target any branch or tag once the workflow is available. The dispatch API requires a caller-selected branch or tag `ref`. Sources accessed 2026-09-21:

- [GitHub workflow_dispatch event](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflow_dispatch)
- [GitHub create workflow-dispatch endpoint](https://docs.github.com/en/rest/actions/workflows#create-a-workflow-dispatch-event)
- [GitHub workflow ref/SHA variables](https://docs.github.com/en/actions/reference/workflows-and-actions/variables)

The first checkout has no explicit `ref`; therefore it follows the dispatched branch/tag. There is no `github.ref == 'refs/heads/main'`, default-branch HEAD equality, `GITHUB_WORKFLOW_SHA`, or reviewed dispatcher identity check. The step name “from the default branch” is not an enforced condition. A caller-selected non-default ref can select different workflow, validator, and shell bytes. This violates the claimed reviewed-default-branch boundary and leaves caller-selected ref bytes outside the repository authority chain.

### RT-VAL-002 — validator is substring-based, not semantics-aware (high)

Required tokens in comments satisfy the validator. A command can be masked with `|| true`, and job-level write permissions such as `packages: write` are missed because the permission regex only recognizes exactly two leading spaces and the forbidden list is incomplete. Thus the published `12/12` attack result is genuine but materially incomplete; it does not establish fail-closed trigger semantics.

### RT-EVID-003 — failure checksum retention is not guaranteed (high)

The always-run clean-proof step executes `test ! -s "$EVIDENCE/post-status.txt"` before creating `checksums.sha256`. A dirty candidate failure exits the step before checksum creation. The upload step still runs, but the failure artifact lacks the promised checksum ledger. “Success/failure artifact/checksum retention” is therefore not met.

### RT-CI-004 — CI provenance overclaim (medium)

The run is green, but its checkout log proves merge commit `304cda0...`, while the reviewed source is `f55d971...`. Local exact-byte tests remain useful; the CI run must not be labeled an exact-head run.

## Positive controls retained

The exact source does contain useful controls: required lowercase 40-hex string validation; top-level `contents: read`; exact candidate fetch and detached checkout; candidate HEAD/tree checks; repository operations readiness → index → authority → manifest/file identity closure; exact integer checks that reject Boolean confusion; candidate workflow path/blob/SHA-256/size binding; intended credential scrub before candidate execution; one job; bounded timeout; `cancel-in-progress: false`; always-uploaded evidence.

Those controls do not compensate for the default-ref gap or the validator false accepts.

## Required remediation

Publish a fresh successor; do not amend or relabel this frozen rejection.

1. Enforce and record default-branch dispatch identity before any candidate-dependent work: explicit main checkout/ref, `github.ref` and workflow SHA/default-head equality, and an operational dispatch contract that always supplies `ref=main`. Because the selected ref also selects workflow bytes, protect/approve the default-branch workflow itself; do not treat a self-check in a caller-selected workflow as independent authentication.
2. Replace substring validation with parsed YAML/job/step validation plus shell-aware checks. Reject every job-level permission except the intended read-only set, comments/dead tokens, command masking, skipped authority steps, and altered checkout ref.
3. Produce checksums before asserting clean status, retain an explicit failure verdict, and verify checksum presence in the upload contract.
4. Run CI that explicitly checks out and records the frozen head rather than relying on a synthetic PR merge.
5. Repeat the original 12 attacks plus the seven false-accept regressions before another independent review.

No workflow dispatch, merge, PR/source mutation, authority/readiness publication, deployment, permissions change, external message, paid API, or physical work occurred. PR #238 remains draft and unmerged. Phase 1 remains **IN_PROGRESS**; source bodies remain `0/4`; Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`.
