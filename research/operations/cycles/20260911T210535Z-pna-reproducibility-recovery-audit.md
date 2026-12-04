# Cycle 37 — PNA reproducibility recovery audit

- Cycle ID: `20260911T210535Z`
- Mode: lead-agent recovery audit; **not** a Council specialist execution
- Actual orchestrator execution reference: `/root`
- Specialist starts/completions this cycle: `0 / 0`
- Main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Operations pre-head: `a7872c2b94bee2bc9d5cc71e3808f08c0c52775f`
- Review head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`

## Outcome

The initial Particle/Nuclear/Atomic reproducibility task remains honestly terminal `failed`. It began at `2026-09-10T22:58:20Z` with run ID `20260910T2258Z-pna-repro` and execution reference `/root/pna_repro_cycle14`, then was closed at `2026-09-10T23:24:34.790Z` after the reference disappeared from the live registry. No final report, task-owned partial artifact or output hash returned. The historical task is not rewritten.

The PNA synthesizer remains queued and dependency-blocked. A new bounded retry is eligible because the blocker was runtime interruption, not an adverse scientific result; no running owner exists; and the five available theory/computation/experimental/literature/skeptic predecessor reports remain intact. Their recorded SHA-256 values were independently recomputed **5/5 exact**.

Decision: queue `phase1-recovery-1/particle_nuclear_atomic::reproducibility_reviewer` for a later actual task-scoped execution. This audit does not start or complete it.

## Retry acceptance contract

The new role must authenticate the exact main and draft-review heads, verify the five predecessor report hashes, rerun the narrow water controls and stable PNA attacks without changing fixtures, and return every acceptance/rejection/error with actual run provenance. It must preserve stable IDs, source access dates, units, boundary assumptions, evidence grades, unknowns, dissent and falsifiers. Isotope/nuclide status stays `UNRESOLVED` absent sample-linked calibrated evidence. A digital replay cannot be called a physical experiment or practical creation.

Ownership is read-only reproducibility artifacts plus terminal report. No code, branch, PR, equipment, physical experiment, paid service or external contact is authorized by this task.

## Fresh authoritative source check — accessed 2026-09-11

- `SRC:PNA:RECOVERY:CIAAW-SAW-2024` — CIAAW's current table still lists H `Z=1`, `[1.00784, 1.00811]`, and O `Z=8`, `[15.99903, 15.99977]`, dimensionless and scoped to normal materials: https://ciaaw.org/atomic-weights.htm. Evidence grade `A2`; not a sample assay.
- `SRC:PNA:RECOVERY:CIAAW-ISO-2024` — current representative amount-fraction intervals are H-1 `[0.99972,0.99999]`, H-2 `[0.00001,0.00028]`, O-16 `[0.99738,0.99776]`, O-17 `[0.000367,0.000400]`, O-18 `[0.00187,0.00222]`, mol/mol: https://ciaaw.org/isotopic-abundances.htm. Evidence grade `A2`; not Project Om feed/product measurement.
- `SRC:PNA:RECOVERY:NIST-H-O` — NIST evaluated hydrogen and oxygen nuclide tables remain accessible at https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=H and https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=O. Evidence grade `A2`; representative/evaluated data, not sample-specific evidence.
- `SRC:PNA:RECOVERY:BIPM-MOLE` — the mole contains exactly `6.02214076e23` specified entities: https://www.bipm.org/en/si-base-units/mole. Evidence grade `A0`; this supports entity-count arithmetic only.

Measured data this cycle: none. Modeled output this cycle: none. Analytical audit output: lifecycle and SHA-256 checks only. Device/upstream energy, physical resources, yield and emissions remain `null`/unmeasured.

## Stable limitations and gates

- `ASM:PNA:RECOVERY:C37:CHEMICAL-SCOPE:v1`: current water is a closed analytical chemical-rearrangement ledger using existing H2/O2.
- `ASM:PNA:RECOVERY:C37:UNRESOLVED:v1`: no sample-linked isotope assay exists.
- `CTR:PNA:RECOVERY:C37:STRICT-VS-GENERIC:v1` remains **OPEN**: strict water controls reject mutations, while generic Brahma previously accepted semantic attacks.
- `UNK:PNA:RECOVERY:C37:PRODUCTION:v1`: physical yield, device/upstream energy, resources and emissions remain unknown/null.
- `FAL:PNA:RECOVERY:C37:INTERRUPTION:v1`: only an authenticated, task-owned, pre-failure report can overturn the no-output finding.
- `FAL:PNA:RECOVERY:C37:FREEZE:v1`: any fail-open semantic attack, missing source/run binding or non-green full gate keeps freeze rejected.

Vishnu: `REJECT_CONTRACT_FREEZE`. Mahesh: `ALLOW_DIGITAL_ANALYTICAL_RETRY_ONLY`; physical, isotope-handling and nuclear work remain blocked. Phase 1 stays `IN PROGRESS`.

## Validation performed

- Local predecessor report SHA-256 verification: **5/5 PASS**.
- Execution-state semantic audit: failed record terminal and preserved; output/output hash null; no running PNA owner; synthesis dependency not ready.
- The unchanged repository test suite was not rerun. Latest required gate remains `79/80`, blocked by missing `fastapi`; this audit makes no code change and does not treat the previous partial gate as green.

Machine-readable evidence: `research/operations/cycles/20260911T210535Z-cycle37-artifacts/pna_reproducibility_recovery_audit.json`.
