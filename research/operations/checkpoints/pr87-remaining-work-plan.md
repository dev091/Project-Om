# Project OM remaining-work plan after PR87 integration

Recorded 2026-09-17 UTC / 2026-09-16 America/New_York. This is a bounded planning
checkpoint, not a canonical lifecycle update, approval, or live worker heartbeat.
Re-read current refs and review receipts before continuing.

## Inputs and delivered work

Passed Unicode dependency: PR86 head 35475a9b28bc927ce6eaac77b399498294b2215e.
Integrated candidate: PR87 head 294235acce6b89907b4dbf605a4e5ea5b94d7a9f,
tree 32747d5d704b9204dc548ef53234b74d1370afbb. Operations source ledger snapshot:
e55892fca72ef05af8b3af2147afdf084d7796f2. Main remains
9a6265a503dcaf2e56298927355859e9e8aa6b9c.

The 108 selected source-mapping paths are integrated without modifying 417 base
blobs. Both existing exact-head workflows succeeded; full suite is 532/532 twice.
The lead assistant independently rechecked the bytes/logs as a second algorithm,
not an independent model reviewer, and ran 81 targeted tests locally. A concurrent
integration workstream authored PR87; this pass did not overwrite or take credit
for its code. The lead's separate four-file context-coherence data repair replaces
an internally mixed-snapshot index and publishes matching summaries atomically.
See validation/context-coherence-pr87/README.md for before/after evidence.

## Completion order and objective exit criteria

### R1 — Combined exact-head review (NEXT; fresh reviewers not invoked by this pass)
Prerequisite: keep PR87 executable SHA frozen and verify both completed CI runs.
Review responsibilities: Safety/identity boundaries, and Metrology/reproducibility.
Both must inspect the new combined head, including source_mapping.py interaction
with the current artifact policy; PR86 approvals are not transferable by ancestry.
Exit: real independent invocation/result receipts bound to the same SHA/tree;
all findings addressed and scoped verdicts explicit. Submitted GitHub reviews and
operations reviewer receipts are separate evidence. Do not invent usernames,
assign nonexistent agents, or count subprocesses/lead self-review as reviewers.

### R2 — Four source-evidence slots (parallel read-only planning; NOT closed)
Inspect the preserved source-rights-ledger.snapshot.json and validated shared-key
mapping. The mapping currently accepts four identities but authenticates zero
publisher bodies. Three WebBook/SRD69 slots carry
WITHHOLD_PENDING_EXPLICIT_PERMISSION for full-body repository retention and
republication. Do not change those holds to PASS or publish full pages merely
because a URL can be retrieved. Obtain a documented permissible-use disposition
from the rights owner/maintainer first. Bounded facts/citations remain distinct.
The Rossini 1931 NIST publication slot has a separately recorded citation/notice
permission assessment; it still needs the required primary acquisition and
independent acquisition receipts, content hashes and identity checks.
Exit for EACH slot: allowed retention basis, exact source identity, complete body
where permitted, required transport/acquisition provenance, genuinely independent
comparison, and domain review against the referenced water claim. No invented TLS
or publisher identity; two calls through one proxy are not independent methods.

### R3 — End-to-end Phase1 acceptance dossier (depends on R1 and applicable R2)
Run the documented intent-to-water-blueprint path with source evidence, units,
resource accounting, uncertainty, stable decomposition IDs, provenance and explicit
Vishnu/Mahesh dispositions. Keep unsupported claims unsupported. Check persistent
workbench/improvement-ledger continuity on the chosen integrated successor; do not
repeat unchanged rejected PR2 just to manufacture activity.
Exit: reproducible output and regression suite on one frozen candidate, traceable
claim-to-source evidence, explicit unresolved items and genuine required reviews.
A deterministic water-reference CLI alone is not the whole Brahma research kernel.

### R4 — Governed main integration (depends on accepted R1/R3 requirements)
Select one reviewed cumulative candidate; do not merge every old/open PR. Preserve
negative histories, avoid reverting current Brahma decomposition, and rerun exact
release-candidate tests after any code change. Maintainer integration authority
must be resolved; this task has not merged or deployed anything. Superseded PR
cleanup must preserve provenance and not be confused with scientific acceptance.

### R5 — Next product capability (after a stable accepted computational baseline)
Connect bounded evidence-backed pathways to the generic Brahma engine, add a real
validated scientific solver/reference comparison, and track measured improvements
on a protected evaluation workload. Research contracts and test counts alone are
not these capabilities. Permanent worker hosting, API spend, physical fabrication
and credentials are separate designs/authorizations, not hidden steps here.

## Known barriers, not generic approval language

R1 needs real fresh reviewer execution in a capable/authorized host. This pass
has no independent specialist invocation. R2 includes three explicit repository
rights holds plus acquisition-provenance requirements; software cannot grant
rights or fabricate independent observations. R3/R4 need the actual combined
acceptance evidence. None is resolved by calling existing CI green.

## Process guardrails

Use the existing PR87 workstream; do not create a duplicate integration branch.
Publish all derived context files from one verified snapshot in one commit and
check freshness again before claiming current status. Use task-specific exact
source errors rather than generic lookup failure. No scheduler, paid backend,
credential, canonical ledger, main, authority or physical execution changes.
