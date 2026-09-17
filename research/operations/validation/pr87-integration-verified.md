# PR87 — completed additive integration and validation

Recorded September 16, 2026, America/New_York. Status: **implementation pushed;
combined software checks passed; new-head independent review not yet performed
by this turn**. This is not a Phase 1 acceptance or main-merge certificate.

## What changed

The previously missing source-mapping dependency is assembled on passed PR86,
not on rejected PR85. The base is `35475a9b28bc927ce6eaac77b399498294b2215e`.
The final executable candidate is `294235acce6b89907b4dbf605a4e5ea5b94d7a9f`,
tree `32747d5d704b9204dc548ef53234b74d1370afbb`, in draft PR87 on
`integration/pr86-source-mapping-108-20260917`.

All **417 existing PR86 files are unchanged**. Exactly **108** selected PR70
blobs were added: one source-mapping runtime module, ten test files and 97 sealed
historical evidence fixtures. Their total is **521,919 bytes**. Each was checked
against the original selection's path, mode, Git blob, byte count and SHA-256.
Historical fixtures are not new research or newly authenticated publisher data.
The old PR70 decomposition was not imported. No whole-branch merge occurred.

Four support files were added: the exact selection manifest, an additive-layout
and full-byte verifier, eleven layout regression tests, and a read-only CI
workflow. The full change is **112 added files, zero deletions**, producing 529
tracked files. No existing Brahma, Unicode-profile, context-tooling or golden
output file was replaced. The verifier rejects missing/changed base files,
collisions, duplicate selections, wrong modes/identities and undeclared additions.

## Execution and validation

The final custom GitHub run `35176681209`, job `105059820645`, completed SUCCESS
on the exact executable head. The inherited Unicode workflow run `35176683612`
also completed SUCCESS on that head; neither is an independent reviewer.

- Supported CI runtime: CPython 3.12.14 / Unicode database 15.0.0.
- Complete discovered suite: **532/532 PASS with seed 0 and 532/532 PASS with
  seed 1**, zero failures/errors/skips. The same suite was repeated, not 1,064
  distinct tests. Counts include imported and new tests.
- Compilation, exact-head check, additive audit and unchanged checkout: PASS.
- Analytical safe-water replay: two identical 7,424-byte outputs, each matching
  the unchanged tracked golden. SHA-256:
  `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.
- Mapping module: **4 identity mappings valid, 0 authenticated external source
  bodies, 0 gate promotions**. The explicit non-authority boundary remains.
- All three complete operations ledgers at `e55892f...` were read and audited:
  **9,567,534 bytes**, complete bodies with Git and SHA-256 identity and strict
  JSON, followed by generated compact summaries.

The CI artifact was downloaded through the authorized connector and its digest
matched GitHub metadata. Both full logs were re-parsed: 532 unique test names and
one successful result per test block. The candidate archive was rebuilt into Git
objects locally and reproduced the exact published 529-file tree. All selected
files and the full context bodies were checked again locally. Only the isolated
11 stdlib layout tests were executed locally; the scientific full suite was not
rerun on the local unsupported Python 3.13.5 runtime.

Artifact `10479256110`: 3,617,076 bytes, SHA-256
`7826ed6545bef3cc787643798703d8eb72227cc0a178da5f3c53c587c137a0e0`.
Full logs: 86,834 bytes each; SHA-256
`d5b33cc95b85a6ba12f88bae659162c16c21437f22af151ad78860997034c54e`
and `f31a3ed0bec1f7a40fcad4bf2d5aa22ded7867425c30d0a1ccaecce009aac198`.

## Context and concurrent work

Another actor refreshed the operations index at `90a242a77a324f2aa6253903db90da240037bdca`
while this work ran. Comparison with parent `e55892f...` showed only index and
summary changes, not canonical-body changes. The refreshed index matches the
source blobs independently read by this CI. Its small state summary was read
back successfully. It was preserved, not overwritten to duplicate a refresh.
The current state body is 3,817,452 bytes, blob
`c77fc6ab51f31297bfba275997262e1548ca86a4`. Future source changes still require a
freshness check; readable snapshots do not establish continuous worker liveness.
The root recovery note now points to this integration instead of presenting the
old PR82 review queue as current. Older handoffs remain historical evidence.

## Negative evidence retained

Preparation run `35176440163` correctly reported incomplete assembly before the
108 blobs were attached. It was not relabelled a passing integration. The first
local log matcher also stopped on interleaved test-class setup diagnostics;
block-aware reconciliation resolved the parsing issue without editing source
logs, skipping tests or weakening their assertions.

## Remaining acceptance work

PR86's Unicode repair retains its exact-head independent PASS receipts. This
new combined PR87 has implementation and automated evidence only; it requires
fresh independent Safety and Metrology review, not automatic transfer of PR86's
approvals. No independent agents were invoked in this turn.

Four source-identity mappings are now integrated, but publisher authentication,
independent acquisition, source-body bytes and rights dispositions are separate
repository gates. They remain unpromoted. Main, canonical task ledgers, original
rejections, schedules, credentials, paid services, physical permissions and Phase1
acceptance were not changed. Do not repeat the completed 108-file assembly;
use the exact new head and its evidence for the next review/acceptance task.

Machine-readable checkpoint:
`research/operations/checkpoints/pr87-source-mapping-integration.json`.
Evidence: https://github.com/dev091/Project-Om/pull/87
and https://github.com/dev091/Project-Om/actions/runs/35176681209
