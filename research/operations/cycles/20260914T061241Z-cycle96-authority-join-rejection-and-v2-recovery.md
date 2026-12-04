# Project Om Cycle 96 — authority-join rejection and v2 recovery

- Cycle ID: `20260914T061241Z-cycle96`
- Operations start head: `2462a55676cb11cb4ae41e30cb4cb09e8c21f5e9`
- Start note commit: `bb20f806c2c6f0e94482d96559d3990e9f0eccdc`
- Scope: bounded analytical/repository work only; no physical execution, deployment, raw-body publication, paid API, permissions, credentials, billing or external messaging.

## Preflight and ownership

The lead assistant read the required main and branch-specific governance files from their current refs, the latest operations state and Cycle 93–95 evidence, and current PR heads/reviews. PR heads were unchanged: #1 `934fc0194b014b65588191f61ec698ffe1d864d0`, #2 `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`, #3 `d2800e79b6cea92058e587e860553d44f3442fcf`, and #29 `ad4f55ca571ffc5f08d68ed647dc33a57a35d058`; all remained draft/open, unmerged and without reviews. The cycle recorded exclusive task ownership before each specialist start and used unique artifact paths.

Exact repository inputs remained disjoint: PR #29 `benchmarks/water_reference.json` (`7d58dd94c81368396115dd7de4c29222291778ca`, 5,498 bytes, SHA-256 `a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e`) names `SRC-WAT-*`; the Cycle93 envelope (`415b06ced9975eb68f5c6ff36593194d5c38c357`, 32,075 bytes, SHA-256 `05074ba95222c1ae41556c5afc7fbe5f9e88885df64201bcb1c915032c8d9f7a`) contains only opaque `SB-001..004`. No shared authority key exists.

## Actual specialist work

### 1. Epistemology/frontier principal investigator

Runtime `/root/cycle96_authority_join` produced a v1 authority-join contract. It kept all actual mappings `0/4`, all rows `UNRESOLVED_NO_AUTHORITY`, all rights `WITHHOLD_PENDING_PERMISSION`, authenticated/publishable bodies `0/4`, and raw publication/gate promotion `0`. Its supplied matrix passed `24/24 ×2` byte-identically; a preliminary `22/24` failed receipt was preserved. Exact candidate head: `102138771e1fe9cfb697a5452d1f4e031ca462fc`; 12 payloads plus manifest were read back exactly.

### 2. Independent Safety skeptic/red-team

Runtime `/root/cycle96_authority_join_safety` authenticated the fixed v1 target `65/65` and replayed the supplied validator `24/24 ×2`, but independently **rejected** it. Fresh matrix result was `16/30 ×2`: 13 unsafe accepts, one untyped error, zero false rejects. Findings `C96-SAF-001..006` cover caller-forged repository authority, caller-supplied publisher proof, open schemas/hidden promotions, mutable evidence transcription, keyword-only Rossini inference, and malformed gate containers. The rejection is immutable at head `344132d2cfea97dd5f4beda6e5ac7492f5c19c39`; nine review payloads plus manifest were exact-readback. No v1 acceptance was recorded.

### 3. Scientific-computing computational scientist

Runtime `/root/cycle96_authority_join_v2` produced a separately versioned v2 recovery. Authority comes only from a verifier-owned fixed-path repository index: exactly two immutable repository records are present, while approved shared keys, publisher receipts and rights permissions are all zero. Caller authority fields, aliases, unknown keys, hidden promotions, mutable evidence transcriptions, keyword-only employment inference and malformed containers fail closed with typed outcomes.

The bounded suite passed `66/66 ×2` byte-identically: retained v1 `24/24`, retained Safety `30/30`, and new regressions/controls `12/12`. Unsafe accepts, false rejects, untyped errors and file-descriptor delta were `0/0/0/0`. Lead replay independently returned the same 16,938-byte receipt and SHA-256 `8ad3480c2ac58b989178334f552cbb49252a95d0bff3458aaea7202bb5bdeb8c`. All six findings are locally closed, but this is only `PASS_BOUNDED_CANDIDATE_PENDING_FRESH_EXACT_HEAD_INDEPENDENT_SAFETY`. Exact v2 candidate head: `2cc45fd85300864ae3b5d62ca2ca5db6e8796d7e`; 13 payloads plus manifest were exact-readback.

## Current evidence and gates

Official NIST policy evidence accessed 2026-09-14: [Open License](https://www.nist.gov/open/license), [Copyrights and Disclaimers](https://www.nist.gov/copyrights-disclaimers), [Journal of Research Volume 6](https://www.nist.gov/nist-research-library/journal-research-volume-6), and [NIST Chemistry WebBook](https://webbook.nist.gov/). The sources support a conservative disposition: SRD/WebBook content may be copyrighted or licensed; the broad NIST-employee reprint rule does not establish every work's authorship or source-specific applicability. Full-body publication therefore remains withheld.

Phase 1 remains `IN_PROGRESS`. Actual mappings, authenticated bodies and publishable bodies remain `0/4`; raw bodies published `0`. RPV-009 remains operationally blocking; system Safety, Vishnu and freeze remain rejected; Mahesh remains `DIGITAL_ONLY`. No scientific, institutional, physical or platform-capability certification was made.

## Next dependency

Run a fresh independent Safety challenge against exact v2 head `2cc45fd85300864ae3b5d62ca2ca5db6e8796d7e`. Metrology may start only after that fixed-head Safety review passes. Genuine source-body authentication still requires an authorized publisher-authenticated second path and explicit `SB→SRC→URL` authority records; the cycle does not manufacture them.
