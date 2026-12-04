# Project Om Cycle 38 — PNA recovery, synthesis and next Phase 1 backlog

- Cycle ID: `20260911T220358Z`
- Main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Review/draft PR head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Lead execution reference: `/root`
- Actual specialist executions: `2`

## Completed roles

1. `phase1-recovery-1/particle_nuclear_atomic::reproducibility_reviewer` — run `20260911T220358Z-pna-repro-recovery`, execution `/root/pna_repro_recovery_c38`, output SHA-256 `e74c015c363b33253314c469ffe45bca13f6f5727f842163abab19274e874b3a`.
2. `phase1-initial/particle_nuclear_atomic::synthesizer` — run `20260911T220358Z-pna-synthesis`, execution `/root/pna_synthesis_c38`, output SHA-256 `239f9f4a86e021cc32e3fbe341e699760483b7f22ae35f420823f23bf414163b`.

No other role is counted. The original interrupted PNA reproducibility task and both interrupted QI tasks remain terminal failures.

## Actual result

The PNA recovery authenticated its heads, verified five predecessor report hashes and four review-head water file bindings, reproduced 13/13 focused water tests, matched the 7,424-byte CLI output to the stored golden, and independently recomputed the atom ledger. Strict water mutations were 12/12 rejected. Generic Brahma/evidence mutations were 12/12 accepted fail-open.

The synthesizer preserved this adverse result and produced a typed contract candidate only. Internal synthesis checks passed JSON 2/2, contract assertions 15/15 and output hashes 2/2. The candidate is not integrated, independently reviewed, accepted, frozen or merged.

The benchmark remains a digital chemical-rearrangement ledger using existing H2/O2. Isotope and nuclide identity remain `UNRESOLVED`; nuclide conservation remains `NOT_EVALUATED`. No sample, physical conversion, nuclear transformation or practical creation was observed. Physical yield, rate, purity, device/upstream energy, resources and emissions remain `null`/unmeasured.

Current authoritative CIAAW, NIST, BIPM and IUPAC sources were checked on `2026-09-11`; source URLs, quantities, units, evidence grades and limitations are preserved in the role artifacts. Reference and population tables are not sample measurements.

## Initial queue terminality

All 104 initial tasks are now terminal: 101 completed and 3 failed. One additional PNA recovery task completed without overwriting the failed predecessor. Terminality is not consensus or scientific acceptance.

## Gates

- Latest required full gate: `79/80`, blocked by missing `fastapi`; not green.
- Vishnu: `REJECT_CONTRACT_FREEZE`.
- Mahesh: `ALLOW_DIGITAL_ANALYTICAL_ONLY`.
- Phase 1: `IN_PROGRESS`; explicit exit gates remain open.
- Draft PR is open/unmerged; `main` is unchanged.

## Next bounded backlog

The approved Phase 1 plan prioritizes correctness, fail-closed gates and a green reproducible kernel. Three dependent tasks are queued:

1. P0 Scientific Computing implementation: typed PNA identity plus shared provenance/promotion enforcement and stable regressions on a review branch/draft PR; affected/full gate required.
2. P0 Safety/Governance skeptic review: dependency on the exact implementation head; independent public-API attacks and gate decision.
3. P0 Metrology reproducibility: dependency on implementation and skeptic outputs; byte/semantic replay and explicit Phase 1 exit-gate adjudication.

Only the implementation task is dependency-ready. The two independent reviews must not start before its exact code/test artifacts return. The machine-readable backlog is `research/operations/cycles/20260911T220358Z-cycle38-artifacts/phase1-remediation-backlog.json`.
