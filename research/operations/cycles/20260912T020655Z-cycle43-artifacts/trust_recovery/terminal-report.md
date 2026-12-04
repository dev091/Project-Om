# Cycle 43 Remediation 2 trust integration recovery

## Terminal outcome

One actual task-scoped `scientific_computing::computational_scientist` execution completed. The failed Cycle 42 seven-file candidate was authenticated and preserved as the recovery base. The recovery replaces its in-module trusted maps with a module-adjacent immutable manifest whose exact bytes are rooted by SHA-256 and whose accepted entries bind repository/operations revisions, paths, SHA-256 payload digests and Git blob IDs.

The bounded repository-backed authentication requirement is functionally satisfied for pinned artifacts. It is not a general network identity system: unsupported or future runs fail closed until a separately reviewed manifest update. No source with `EXPLICITLY_UNAVAILABLE` bytes can earn provenance `PASS`. The inherited P01 synthetic byte string is still accepted so the immutable predecessor harness remains usable, but its report is explicitly downgraded to provenance `NOT_EVALUATED` and evidence `SPECULATIVE`; it is never represented as an authenticated CIAAW response.

An independent root review found a critical defect in the first recovery candidate: it associated locally staged `cycle40-agent-output/recovery` paths with PR code revision `8120f04...`, but exact GitHub fetches at those revision/path pairs returned 404. That candidate was not publishable. The correction was authenticated and completed in this same run before any remote write: repository-positive entries now use durable operations artifact commit `e6e3a4860f53f8d29a5a4c3afa83db7674598a7b`, exact `research/operations/cycles/20260912T000035Z-cycle40-artifacts/safety_review_recovery/...` paths, and Git blobs `ecd1afc9...` / `a916c0b2...`. The old path/revision is retained only for the legacy local control and can never earn provenance `PASS`.

The parent orchestrator subsequently published that corrected candidate as draft-PR head `745c056d76849ebbd7a77ffda0f52059b0fc328d`. GitHub CI run `34668003250` job `103483753700` then exposed a second, CI-only defect: `tests/test_pna_contract.py` read the local staging path at import time, so a clean checkout failed collection with `FileNotFoundError` after 83 other tests ran. This same task/run remained open for correction. The tests now use checked-in byte-source copies under `tests/fixtures/pna/`; their SHA-256 and Git blob IDs exactly equal the durable `e6e3...` artifacts, while authority remains the manifest-pinned operations revision/path. There is no runtime fetch and no local staging dependency.

## Authenticated start and recovery base

- Cycle `20260912T020655Z`; run `20260912T020655Z-rem2-trust-recovery`; started `2026-09-12T02:06:55.535Z`; execution reference `/root/c43_rem2_trust_recovery`.
- Operations start commit `ca04b4b2079a7bd29115e1433769ac1577b9461c`; state blob `1b356e652788fb2d43f10d08d67c51d251a98690`.
- Main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`; draft PR #1 open/draft/unmerged at `8120f04aa128199ebc2d0a2117c15181e81c309d`; PR #2 open/draft/unmerged at `c978898184b815655597715882f09d2bb0cb0c9c` and not used.
- Draft PR #1 was published during this lifecycle at `745c056d76849ebbd7a77ffda0f52059b0fc328d`. Its remote `tests/test_pna_contract.py` blob `26891b3c...` matched the local pre-correction blob before edits.
- Failed Cycle 42 evidence commit `954a9e561d6009fd78b4e3f7af309d0bbdc1dc6b`; terminal blob `ff13428ecca86263905d59d7f3c609b286c1e9e2`; diff blob `4d27fc94a6bf32c1e120045779993c27856d05c3`.
- Durable Cycle 40 artifact commit `e6e3a4860f53f8d29a5a4c3afa83db7674598a7b`; exact harness blob `ecd1afc9fca979ba519238668ba26fe5c2adf12f`; exact sources blob `a916c0b2a3213cad682ab8a7466d6ee47debc783`. Both exact revision/path fetches succeeded before the correction.
- Before edits, all six authoritative main files matched their supplied blobs. All seven local candidate files matched Cycle 42's recorded after blobs. The tree had no Git metadata and was correctly classified as uncommitted failed-candidate evidence, not as the remote PR head.

## Implementation

- `src/brahma/pna_trust_manifest.v1.json` is the reviewed-data candidate trust inventory. It keeps the PR code revision, durable Cycle 40 operations artifact revision, and failed Cycle 42 candidate revision in separately named authority fields. Repository-positive entries bind the durable operations artifact revision/path; the two legacy controls retain non-authentication trust classes.
- `src/brahma/pna_trust.py` authenticates the manifest's fixed origin and exact SHA-256 before parsing; rejects unknown/missing schema fields; validates repository paths/revisions; recomputes SHA-256 and Git blob IDs for payloads; and rejects absent tuples.
- `src/brahma/pna.py` delegates run/source authority to the loader. A caller boolean or self-consistent caller digest is necessary only as input shape and is never sufficient for `PASS`. Repository evidence-bundle bytes can receive `PASS`; local controls can only receive `NOT_EVALUATED`.
- `tests/test_pna_contract.py` reads checked-in `tests/fixtures/pna/cycle40_{review_harness.py,sources.json}` copies only as byte sources while binding the positive request to the exact durable operations revision/path/URL. Stable regressions verify the copies against manifest SHA-256/Git-blob fields, cover root loading, manifest tampering, unsupported runs, unavailable bodies, legacy synthetic-control downgrade, exact durable path/revision fields, and reject a PR-head/local-path substitution.

No PR #2 feature code or Workbench runner was imported or executed. Command processes were not counted as agents.

## Published CI failure and clean-tree correction

- GitHub CI run `34668003250`, job `103483753700`, exact head `745c056d...`: **FAIL**; 83 tests ran, then collection failed because the old local staging path was absent. This failure is preserved in `logs/github-ci-run-34668003250-failure.json` and is not rewritten as success.
- Clean-tree method: copied the local candidate through a tar stream while excluding `research/operations/cycle40-agent-output`, `__pycache__`, and `*.pyc`; explicitly confirmed the excluded operations path was absent.
- Fixture harness: SHA-256 `b9b4b857...`, Git blob `ecd1afc9...`; fixture sources: SHA-256 `8fcad5a2...`, Git blob `a916c0b2...`. Both exactly match the immutable manifest and durable operations artifacts.
- Runtime network fetch: **none**.

## Verification

- `py_compile`: PASS.
- `compileall -q src tests`: PASS.
- Immutable Cycle 40 harness: **55/55** expected dispositions; G01-G12 **12/12 rejected**, W01-W12 **12/12 rejected**, R01-R28 **28/28 rejected**, P01-P03 **3/3 accepted**, zero unsafe acceptances and zero false rejections.
- P01 now reports provenance `NOT_EVALUATED`, derived evidence `SPECULATIVE`, isotope `UNRESOLVED`, nuclide `NOT_EVALUATED`, physical execution false.
- Earlier corrected affected tests: **37/37 PASS**; final clean-tree affected tests after the fixture regression: **38/38 PASS**.
- Earlier corrected required full discovery: **97/97 PASS**; final clean-tree full discovery: **98/98 PASS** (with one Starlette deprecation warning).
- Repository-backed positive: provenance `PASS` at exact durable operations commit/path; embedded external source bodies explicitly not authenticated.
- Water golden: semantic match and output SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`. Isotope remains `UNRESOLVED`; nuclide balance `NOT_EVALUATED`; device false; minimum electricity and upstream energy null; physical execution false.

Eight nonfinal command/development failures are preserved in `command-receipts.json`: unavailable `/usr/bin/time`, missing `PYTHONPATH` on the first harness invocation, one stale diagnostic-regex assertion, a discovery invocation that selected zero tests, two summary probes that referenced nonexistent energy fields, and two malformed artifact-verifier loops. Corrected final commands passed; none of those attempts is counted as a successful gate. The external CI failure is preserved separately.

The root-review 404 finding and the complete superseded pre-review verification are also preserved rather than rewritten as success. All compile, harness, affected, full, repository-positive and water commands were rerun after the durable-path correction; only those corrected runs are the final gate evidence.

## Review package

- `review.diff` preserves the complete first Cycle 43 diff against old exact PR #1 head `8120f04...`.
- `parent-745c-ci-fix.diff` is the minimal three-path correction against published parent `745c056d...`; dry-run application passed against a reconstructed baseline whose test blob matched the fetched remote blob.
- `recovery.diff` is the smaller Cycle-42-candidate-to-recovery delta.
- `changed-files.json`, `command-receipts.json`, `negative-control-receipt.json`, `source-ledger.json`, `run-manifest.json`, logs, checksums and this terminal report provide the reviewable evidence package.
- No remote mutation, merge, deployment, credential/billing/permission change, external contact, paid API call or physical activity occurred.

## Gates, limitations and next action

- Vishnu: **REJECT_PENDING_INDEPENDENT_EXACT_HEAD_REVIEW**. Functional tests are green, but this execution cannot independently review its own implementation.
- Mahesh: **DIGITAL_ONLY**. This is software authentication and analytical accounting only.
- Contract freeze: **REJECT** pending independent Safety/Governance challenge and Metrology replay of the published exact candidate head.
- Phase 1: **IN_PROGRESS**. No phase exit gate or scientific claim was promoted by this task.

Remaining local implementation blocker: **none for the bounded repository/operations-backed authentication and clean-checkout portability requirements**. The local fix is not yet published and its GitHub CI has not yet run, so remote gate status remains **failed at 745c**. Independent exact-head Safety and Metrology review remains a mandatory review gate, not an implementation defect claimed closed by this executor.

The next bounded action is to publish `parent-745c-ci-fix.diff` on draft PR #1 using a non-forced compare-and-swap update, require green CI on that exact head, then run independent Safety/Governance skepticism followed by Metrology exact-head reproducibility. Those actions are outside this specialist's ownership and were not performed here.

Scientific boundary: software tests authenticate selected repository bytes and fail-closed behavior. They are not a physical experiment, isotope assay, nuclide evaluation, or proof of matter creation. External CIAAW/NIST response-body hashes remain unknown in the inherited evidence package. A repository evidence bundle authenticates its own bytes, not the scientific truth of every embedded statement.

Falsifiers include any accepted G/W/R case, rejected P case, accepted tampered manifest, provenance `PASS` for an unsupported/future run or unavailable body, synthetic P01 bytes described as CIAAW bytes, payload acceptance despite a digest/blob mismatch, changed water golden, or any non-null device/upstream-energy/physical result.
