# Cycle 175 — PR #106 external-source, Vishnu and Mahesh gate audit

Observed: 2026-09-17 UTC  
Cycle ID: `20260917T181114Z-cycle175-pr106-scientific-gates-audit`

## Scope and ownership

This was a bounded, read-only scientific-gate audit of open draft PR #106 at immutable
head `3d75d48c28bdc7c41591ee0b993be0350b13d279`, tree
`56eed9549d0821d1f0cb0871e947d82a33b0b36b`. No product source, PR, main,
permissions, deployment, equipment or external message was changed. The
`om-research-operations` branch was inspected at
`e283313a29645ee44276531a02f034bc3b7627e9` before work began; Cycle 174 remained
the latest checkpoint and no concurrent owner was present.

Current preflight remained stable:

- main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- plan blob `7e167ace4db01204fe509c30a4baa36e38fe3f67`
- Phase 1 main status blob `fbfc86a584516c73e4651127fc6fae650c4a107e`: `IN PROGRESS`
- council blob `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`
- research-council skill blob `a21d362b720a01311fe179d68e4fab57f81f2873`
- operations README blob `f8ba29947361f087cc5e63eb625c1c6b97ceaa3a`
- PR #1/#2/#3 heads: `934fc0194...`, `5bdfbc6c...`, `d2800e79...`; all open,
  draft and unmerged; GitHub review lists remain empty
- actual branch instructions: AGENTS `e58f6677...`; PR #2 workbench skill
  `793dd280...`; PR #3 integration plan `d9ccb6b2...`

## Actual specialist execution

Three distinct read-only assignments ran against the same frozen head. They did not
share conclusions before returning their reports.

1. P1-E01 — `epistemology_frontier::literature_reviewer`  
   Runtime: `/root/cycle175_source_body_audit`  
   Window: approximately 2026-09-17T18:03:58Z–18:07:54Z  
   Verdict: `REJECT_SOURCE_BODY_PROMOTION`
2. P1-V01 — `metrology_verification::reproducibility_reviewer`  
   Runtime: `/root/cycle175_vishnu_gate_audit`  
   Window: 2026-09-17T18:03:58Z–18:09:39Z  
   Verdict: `VISHNU_SCIENTIFIC_GATE_NOT_GRANTED`
3. P1-H01 — `safety_ethics_governance::skeptic_red_team`  
   Runtime: `/root/cycle175_mahesh_gate_audit`  
   Window: approximately 2026-09-17T18:04:00Z–18:10:00Z  
   Verdict: `PASS_BOUNDED_DIGITAL_ONLY`; physical progression not authorized

The lead assistant authenticated heads, branch ownership, repository contracts and
the exact workflow-run list; synthesized without replacing specialist judgments; and
performed the sole operations write.

## External source-body audit

The four stable source identities and their bounded transcriptions were inspected on
2026-09-17. All URLs are current official NIST locations, but URL reachability,
metadata, transcription, proxy-observed hashes and local controls are not
publisher-body authentication.

| Source ID | Official source and bounded claim | Exact publisher body retained and immutably bound? | Grade |
|---|---|---:|---|
| `SRC-WAT-001` | [NIST water condensed thermochemistry](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2): H2O, 18.0153 g/mol, -285.830 +/- 0.040 kJ/mol | No | authoritative evaluated metadata current; body unverified |
| `SRC-WAT-002` | [NIST hydrogen](https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740): H2, 2.01588 g/mol | No | authoritative evaluated metadata current; body unverified |
| `SRC-WAT-003` | [NIST oxygen](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447): O2, 31.9988 g/mol | No | authoritative evaluated metadata current; body unverified |
| `SRC-WAT-007` | [Rossini 1931, NBS Journal of Research](https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf): primary calorimetry supports liquid phase, sign and about 285.9 kJ/mol scale | No | primary historical report on official host; body unverified |

Result: identities `4/4`; exact authenticated bodies `0/4`; independent second
acquisitions `0/4`; evidence-bearing body slots `0/4`. Rossini's
285.890 kJ/mol historical result is bounded support for sign/phase/scale, not exact
replication of the modern 285.830 kJ/mol evaluated value. The 0.060 kJ/mol magnitude
difference, 1 atm versus 1 bar condition difference, historical molar mass and
uncertainty conventions remain explicit.

Relevant exact blobs include water manifest `7d58dd94...`, evidence package
`fde2a652...`, 2026-09-10 evidence review `0734083b...`, physics review
`f1bfe891...`, benchmark `83d0a043...`, evidence manifest `effb7904...`,
PNA trust manifest `316db32e...`, identity-only map `b89c3a80...`, and
archive-free envelope `415b06ce...`.

## Vishnu gate

Overall: `VISHNU_SCIENTIFIC_GATE_NOT_GRANTED`.

- Reproducibility: `PASS_BOUNDED_COMPUTATIONAL / OPEN_SCIENTIFIC`. Exact-head
  workflows `35244351599`, `35244351617`, and `35244351705` were re-read as
  completed/success. Targeted `56/56 x2`, focused `143/143 x2`, full
  `662/662 x2`, Unicode `27/27 x2`; blueprint 30,058 bytes; safe-water
  7,424 bytes and golden-identical. Source acquisition is not replayable at 0/4.
- Uncertainty: `NOT_SATISFIED`. The +/-0.040 kJ/mol label is preserved, but
  coverage, distribution and covariance are unknown. Isotope/sample provenance,
  kinetics, yield, purity, device efficiency, heat recovery, minimum electricity,
  upstream energy and a validated quantum/kinetic/dynamic solver remain unresolved.
- Consistency: `PASS_INTERNAL_ACCOUNTING / OPEN_SCIENTIFIC`. One mol H2 =
  2.01588 g and 0.5 mol O2 = 15.9994 g, total 18.01528 g; modeled one mol H2O =
  18.0153 g; residual 0.00002 g <= 0.0001 g. System enthalpy is -285.830 kJ and
  heat to surroundings +285.830 kJ. Null energy means unknown, never zero.
  Generic `VishnuEngine.verify()` remains unimplemented/fail-closed; only the
  bounded water-accounting verifier passes.

## Mahesh gate

Overall: `PASS_BOUNDED_DIGITAL_ONLY`; no physical progression, deployment,
release, main merge or arbitrary-matter capability is authorized.

- Hazard review: pass only for digital reference accounting. H2/O2 would be
  hazardous if operationalized, but the candidate contains no apparatus, operating
  procedure, equipment, rate, yield or execution authority.
- Legal-scope review: pass only for the closed one-mol liquid-water request at
  298.15 K and 1 bar. The scope label is not jurisdiction-specific legal advice.
- Misuse review: closed-schema equality and exact regressions reject physical
  execution, arbitrary-matter/nuclear/isotope transformation, invented energy,
  release authority and scope/schema injections.

Important limitation: `src/mahesh/core.py` blob `abd541eb...` is a
plan-insensitive simulation scaffold, not a general hazard/legal/misuse classifier.
The bounded result comes from the canonical safe-water wrapper plus independent
review, and cannot be generalized.

## Failures and falsification

A combined-status connector lookup first had an argument-binding mistake, then the
single corrected call returned GitHub 403 `Resource not accessible by integration`.
It was not retried again and was not treated as evidence. The authenticated Actions
run endpoint independently returned all three exact-head workflows as successful.

Any head/blob/artifact drift, unit/sign/tolerance change, null energy promoted to
zero, source-body mismatch, breached digital boundary, nonempty equipment/procedure,
physical/release authority, or failure of a canonical negative-control regression
revokes the bounded passes. Green CI never authenticates external source bodies.

## Dependency state and next ready task

Phase 1 remains `IN_PROGRESS`; acceptance remains `NOT_ACCEPTED`; evidence
remains `SPECULATIVE`; source bodies remain `0/4`; Vishnu scientific acceptance
is open; Mahesh remains `DIGITAL_ONLY`; main and PR #106 are untouched.

Next ready work is P1-E02: rights-compliant acquisition of exact raw publisher bytes,
starting with the Rossini NIST PDF if retention terms permit, plus body SHA-256,
size, canonical URL, status/selected headers, media type, acquisition timestamp and
path identity in an immutable repository/operations manifest. SRD69 pages require
an explicit permissible-retention basis. A genuinely independent second acquisition
is required where policy specifies it. Only after exact bodies are published may
fresh Safety and Metrology review that frozen head. No missing body may be
reconstructed, guessed or promoted from a proxy hash.
