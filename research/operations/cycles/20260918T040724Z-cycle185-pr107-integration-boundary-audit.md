# Cycle 185 — PR #107 integration-boundary audit

- Cycle ID: `20260918T040724Z-cycle185-pr107-integration-boundary-audit`
- Status: `COMPLETED_WITH_BOUNDED_STRUCTURAL_PASSES`
- Recorded at: `2026-09-18T04:07:24Z`
- Repository: `dev091/Project-Om`
- Operations parent: `d1b0ff3e1304d2c8d4dc052fdddb591921300827`
- Frozen base: PR #106 `3d75d48c28bdc7c41591ee0b993be0350b13d279`
- Frozen target: draft PR #107 `9cb4dea3985ecfee3a735082e347bd5c6c170f06`
- Target tree: `fc8877e4a2c44f2bfdb7601b8c89ae35eca928f9`
- Main observed: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Phase: `Phase 1 — IN_PROGRESS`

## Purpose and preflight

Cycle 184 published a closed-schema publisher-manifest sidecar that is permanently non-authenticating. This cycle performed the queued read-only integration-boundary audit: prove the exact PR #106 bytes remain intact, identify every new byte, challenge whether a runtime or promotion path was introduced, and independently replay the frozen evidence. No product, workflow, PR, source manifest, trust loader, gate, or main-branch byte was changed.

The lead assistant re-read the current main plan, Phase 1 status, council configuration, research-council skill, operations contract and Cycle 184 checkpoint, plus `AGENTS.md` at PR #107, the workbench skill at PR #2, and the integration plan at PR #3. Observed heads remained main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`, PR #1 `934fc0194b014b65588191f61ec698ffe1d864d0`, PR #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, PR #3 `d2800e79b6cea92058e587e860553d44f3442fcf`, PR #106 `3d75d48c28bdc7c41591ee0b993be0350b13d279`, and PR #107 `9cb4dea3985ecfee3a735082e347bd5c6c170f06`; all inspected PRs were open drafts with zero GitHub review records. Operations ownership stayed at the expected Cycle 184 parent until this single-writer checkpoint.

## Exact lineage and recursive-tree evidence

GitHub's frozen compare reports PR #107 as `2 ahead / 0 behind` PR #106, with merge base exactly PR #106. The linear, non-merge chain is:

`9cb4dea3985ecfee3a735082e347bd5c6c170f06` -> `6b017b9897f9356841154c70cc1ccb825f8308b1` -> `3d75d48c28bdc7c41591ee0b993be0350b13d279`.

Both recursive Git trees returned `truncated=false`:

| Frozen tree | Entries | Blobs | Trees | Blob bytes |
|---|---:|---:|---:|---:|
| PR #106 `56eed9549d0821d1f0cb0871e947d82a33b0b36b` | 773 | 638 | 135 | 4,271,001 |
| PR #107 `fc8877e4a2c44f2bfdb7601b8c89ae35eca928f9` | 775 | 640 | 135 | 4,311,069 |

All `638/638` PR #106 blobs are preserved by exact path, mode, Git SHA and size. There are no removed or modified blobs. Only the expected ancestor tree entries at `src`, `src/brahma`, and `tests` changed; the other 132 tree entries are identical. Exactly two mode-`100644` blobs were added:

| Path | Git blob | Bytes | SHA-256 |
|---|---|---:|---|
| `src/brahma/publisher_manifest_contract.py` | `65c144d71090194f81593055c1e2ce52e2815563` | 21,116 | `365f90d845525ce8695de63f0ba8d9f4caa76a91b8d28aefd6eb0c32e6ce74de` |
| `tests/test_publisher_manifest_contract.py` | `7b4a2de5e0be0bda5da98bf123cff1fda4a1d604` | 18,952 | `ef9d008fa0fc4d9836f892e277d5a20140cb6d9350303c79a1782282db9654c3` |

The compare contains only those two additions, `+935/-0`. The failed first head remains an honest ancestor; the successor commit changes only the new test's import from `brahma...` to repository-root `src.brahma...`. Both candidate commits are GitHub-unsigned; this is retained as a provenance limitation, not treated as a byte mismatch.

## Runtime, trust and safety boundary

The only consumer of the new module is its new test file. Existing `src/brahma/__init__.py`, runtime code, repository trust loader, source promotion logic, Vishnu checks, Mahesh checks and Phase 1 gates are byte-identical to PR #106. The module does not verify a signature, certificate chain, revocation state, timestamp token, publisher identity or source bytes. Caller-declared issuer, digest and CMS/OCSP/CRL fields can therefore satisfy schema validation, but a successful result remains fixed to `CONTRACT_VALID_ONLY`, `NON_AUTHENTICATING`, `authenticated=False`, and `accepted=False`.

No rejected branch was merged: the target has one-parent linear ancestry from PR #106 and only the two listed new blobs. Cycle 174's exact conclusion that rejected PR #94 and failed PR #100/#102/#104 carrier bytes were absent from PR #106 therefore remains unchanged. Safety additionally confirmed the PR #94 carrier blob `57b7d22...` is absent and the reviewed PR #92 workflow blob `85eb4fc...` remains present.

A frozen dataclass is not a hostile same-process security boundary: Python internals such as `object.__setattr__` or module-global monkeypatching can forge display state. This is not presently a promotion route because the module has no product consumer. Any future runtime or trust-loader integration revokes this bounded pass until authority is independently derived from external cryptographic verification and immutable evidence.

## Exact-head CI and retained red workflows

Successful exact-head workflow `Unicode Device Profile Validation` run `35302309579`, job `105467310291`, checked out head `9cb4dea3985ecfee3a735082e347bd5c6c170f06` and tree `fc8877e4a2c44f2bfdb7601b8c89ae35eca928f9`:

- Unicode profile: `27/27 x2` pass;
- full repository: `684/684 x2` pass;
- full-run log SHA-256: `ef425d3a943a9b7029e270806cd4c46242da43f8a8aca6484e0a49be15f4d504` and `e682202d2c9d70962d50a50fc719df697ad7a2bd25d3caf6bd3b08607e6f24c5`;
- artifact ID `10529934081`, ZIP 32,007 bytes, SHA-256 `31406761ed411a6a25cbbf724ff3a2e02f38397289eac39915d940b9b0e387ae`;
- locally extracted receipt SHA-256 `d86b5ec9c0193ceb7e5f39e3638db7a1213a6251185ad7638348d05a3a7547e7`, with `authority_issued=false`, `promotions=0`, and unchanged checkout.

Two inherited closure workflows remain red and are not relabelled:

- run `35302309590`, job `105467310377`, artifact ZIP SHA-256 `9aa5d38f05ed3c27de4983f2b734d787dce43f6cd47c223dc85b6d0457ba862f`;
- run `35302309577`, job `105467310544`, artifact ZIP SHA-256 `3c8d36608677cd8c7fb350c4b3b7d7c0e48b039c2b4a068e92eac0d2361d2eba`.

The lead assistant downloaded both artifacts. Their exact JSON failure is `BRAHMA_NONAUTHENTICATING_METADATA_MUST_DIRECTLY_PARENT_REJECTED_PR105`. Later workflow steps were skipped. That check is a historical direct-parent pin for the Cycle 173 product recovery; it was not relaxed. These red runs are neither a product regression nor an integration pass. PR #107 remains **not integration-accepted**.

## Actual independent specialist execution

### P1-I01-L — `scientific_computing::synthesizer`

- Runtime ID: `/root/cycle185_lineage_audit`
- Window: `2026-09-18T04:05:46Z`–`2026-09-18T04:06:18Z`
- Independent methods: frozen compare API, complete recursive trees, parent replay
- Verdict: `PASS_LINEAGE_BOUNDED`
- Scope: exact lineage and byte preservation only

### P1-I01-S — `safety_ethics_governance::skeptic_red_team`

- Runtime ID: `/root/cycle185_safety_boundary`
- Window: `2026-09-18T04:03:41Z`–`2026-09-18T04:09:17Z`
- Independent challenges: runtime reachability, authority/status injection, widened scope, carrier import, inherited-red interpretation and hostile same-process mutation
- Verdict: `PASS_INTEGRATION_BOUNDARIES`
- Scope: disconnected, permanently non-authenticating sidecar only

### P1-I01-M — `metrology_verification::reproducibility_reviewer`

- Runtime ID: `/root/cycle185_metrology_boundary`
- Completion: `2026-09-18T04:08:02Z`; the agent connector did not expose its first-call timestamp, so the parent spawn event is the start evidence
- Independent methods: frozen compare/tree/hash replay plus exact-head CI and artifact metadata inspection
- Verdict: `PASS_INTEGRATION_REPRODUCIBILITY`
- Scope: structural and recorded exact-head evidence only

The lead assistant independently repeated the complete recursive-tree comparison, inspected the source/test consumer boundary, downloaded and hashed all three relevant workflow artifacts, extracted both failure JSON files and the successful receipt, and verified current refs before publication.

## Decision, open gates and next ready task

PR #107 is a clean linear two-file sidecar over reviewed PR #106 and earns the three bounded structural verdicts above. It is not merge-ready or integration-accepted while the inherited closure workflows remain red, and this audit does not authenticate a publisher, any XML body, or any scientific claim.

Publisher-authenticated source bodies remain `0/4`; an official GPO/OFR-signed exact-byte manifest is still absent. Vishnu remains `NOT_GRANTED`, Mahesh remains `DIGITAL_ONLY`, Phase 1 remains `IN_PROGRESS`, and main is untouched.

Next ready task: specify and independently review a separate additive sidecar CI policy for PR #107 that preserves the historical PR #106/PR #105 topology assertion unchanged. Any candidate must prove the sidecar's exact parent, two-file allowlist, all-base-blob preservation, permanent non-authenticating result and zero runtime consumers; it must not weaken or relabel the existing closure workflows.
