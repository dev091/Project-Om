# Project OM — reconciled integration closure and remaining work

Scope: completed lead-assistant code/integration validation. Not independent
review, main merge, source authentication, Phase 1 acceptance or physical proof.

## Frozen combined review candidate

- PR: #88; branch `integration/pr86-source-mapping-cycle158`.
- Executable head: `46223a92b0984fdf8b2ba47d9d7454b3eb1fd76d`.
- Exact tree: `62d81bff59dcfbeebd06b9a3b03d69671183d378`.
- Parents: prior PR88 `0fbfba19afc6652f6fc490281a5edf183c1d0c88` and
  PR87 `294235acce6b89907b4dbf605a4e5ea5b94d7a9f`.
- Scientific/code baseline: verified PR86 `35475a9b28bc927ce6eaac77b399498294b2215e`.
- This operations publication commit is not the tested executable commit.

## What this pass changed

The 108 selected files were already integrated on PR88 when inspected. This
pass did not invent or repeat their implementation. It added an executable
exact-Git audit, 24 final helper/interoperability tests, a read-only closure CI
workflow and a concrete completion plan. A parallel PR87 was then found with
identical source integration and separate audit tooling. Both downloaded archives
were rehashed and their complete Git trees reconstructed: all 525 common files
were byte/mode-identical. The four distinct support files from each workstream
were reconciled into one candidate preserving both commit histories.

Only two diagnostic support allowlists were extended to the same eight declared
paths. Generic extra-file rejection tests remain active. No tests were removed,
skipped or weakened. The original 11 PR87 layout tests were retained. No runtime
Brahma, Unicode, source-mapping, context, water or scientific-reference bytes
were changed by the reconciliation.

Final layout: 417 unchanged PR86 files + 108 exact selected additions + eight
audit/support files = 533 tracked files. The 108 selections total 521,919 bytes.

## Executed final-head validation

Full-suite workflow: run `35177578977`, job `105062559018`, SUCCESS.
Closure workflow: run `35177578954`, job `105062558873`, SUCCESS.

- CPython 3.12.14, Unicode database 15.0.0.
- 556/556 full tests passed under hash seed 0; 556/556 under hash seed 1.
- Each run had zero failures, errors and skipped tests. These are repeat runs,
  not 1,112 distinct tests.
- Both executable integration auditors passed on the same final tree.
- Every selected file matched mode, byte count, Git blob and SHA-256.
- All 417 base files were preserved; zero missing selections or undeclared files.
- Four source-ID/body-slot mappings passed; authenticated publisher bodies stayed
  zero and promotion counters stayed zero.
- Analytical water output matched the unchanged 7,424-byte golden in both runs;
  SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.
- Compilation, pinned Unicode profile, historical fixture and unchanged checkout
  checks passed.
- Locally, 35 standalone auditor tests passed. The local Python 3.13 environment
  was not used to claim full-repository execution; the full runs occurred in CI.

The final CI archives were downloaded through the connected GitHub action and
rehashed locally. Their complete logs were reconciled to 556 distinct successful
results per run. The exported final 533-file Git tree was independently
recomputed locally and matched the published tree. This byte recomputation is
not an independent specialist review.

Full-suite artifact: `10479026954`, SHA-256
`91288fae7ebe82cce6cc2707cecb3da2772d688ccd53df14517c1b837cfca2cb`.
Closure artifact: `10479252556`, SHA-256
`29cbc022f696f9fcde3dd6291109f653297ece4eef97fdf58f7b3b4647da851f`.
Full logs, 89,674 bytes each:
- seed 0: `e275459bbf22706594fa0ac431d09dea3190f4d9f8768cb242131f4e3b83b247`;
- seed 1: `9110353643fa43f86910c0f417dab067dfa2f9c4128359bb266133d882d3d64c`.

Earlier 521-, 532- and 543-test evidence remains historical and is not relabelled
as execution on this new head. No new source-code failure was observed in the
final combined suite; that is not a claim of universal correctness.

## Ordered remaining-work plan

1. **Fresh independent integration review.** Review the final SHA/tree above,
   including the integrated source mapping and diagnostic helpers. Require actual
   Safety and Metrology reviewer identities, commands, results and dispositions.
   No independent agent was launched in this pass. Directory discovery found a
   security-review plugin but it was not installed; no installation, billing or
   access changes were made. A handoff document is not a running reviewer. The
   completed PR86 reviews remain scoped to PR86, not this new combined tree.
2. **Source rights and acquisition, in parallel with review.** Preserve the
   historical retention holds for SRC-WAT-001/002/003. Resolve the applicable
   rights basis for private full-body retention, or submit a separately reviewed
   lawful alternative. For SRC-WAT-007, acquire and verify publisher provenance
   and independent corroboration under the supported retention conditions.
3. **New evidence version.** Bind acquisition identity, exact bytes/hash, source
   slot, timestamps and rights evidence in a new reviewable source package.
   Existing historical mapping fixtures intentionally remain at 0/4; do not edit
   their counters to represent a new observation. Mapping 4/4 is not source
   authentication 4/4. Two downloads by one tool are not independent acquisition.
4. **Acceptance and integration.** Only after required source, scientific,
   reproducibility and independent review gates are met should the maintainer
   decide main integration. Do not bulk-merge old rejected or duplicate stages.
5. **Next feature increment after bounded acceptance.** Broader target/pathway
   adapters, an actual validated solver, and explicit process-energy uncertainty
   remain separate Brahma development. They were not implemented in this pass.

## Current rights-policy check and unsent clarification draft

NIST's current guidance distinguishes protected Standard Reference Data from
other employee-created works and Technical Series publications. Its general
website disclaimer preserves product-specific restrictions and copyrighted
exceptions. These pages do not themselves supply a recorded Project OM-specific
permission for the three complete SRD69 bodies. The historical hold is preserved;
this is a conservative project disposition, not a universal legal conclusion.

Checked official policy references:
- https://www.nist.gov/open/copyright-fair-use-and-licensing-statements-srd-data-software-and-technical-series-publications
- https://www.nist.gov/copyrights-disclaimers

Draft only; no message was sent and no permission is claimed:

Subject: Clarification of private research retention for three SRD69 records

Hello NIST Standard Reference Data team,

For a research reproducibility project, we would like to preserve dated snapshots
of three Chemistry WebBook records (water C7732185, hydrogen C1333740, and oxygen
C7782447) in an access-controlled private GitHub repository. The proposed use is
source verification and retention of exact evidence with full attribution, not
resale or public redistribution of the database. Please confirm the applicable
terms, whether full-page snapshots may be retained for this purpose, and any
required permissions, attribution, access restrictions or licensing steps. Please
also advise whether a permitted excerpt or another official archival form should
be used instead.

Thank you,
Rahul

## Durable navigation

Read `research/operations/checkpoints/pr88-reconciled-remaining-work.json` for the
bounded handoff. Re-resolve current refs before status answers. Keep PR87's
historical outputs, but use the reconciled PR88 SHA as the proposed single next
review target; do not assemble the 108 files a third time. No canonical ledger,
context source body, schedule, credential, payment or physical permission was
changed by this pass. Main remains unmerged and Phase 1 remains IN_PROGRESS.
