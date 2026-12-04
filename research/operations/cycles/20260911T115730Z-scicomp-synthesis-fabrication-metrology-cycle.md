# Cycle 28 — Scientific Computing synthesis, fabrication red-team, and metrology computation

- Cycle ID: `20260911T115730Z`
- Scope: one bounded Council cycle; analytical and digital-only work
- Main commit: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Draft PR head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Pre-cycle state blob: `f9b17d63f34df294c899ef1c762f1b704e6f711e`
- Running-state blob: `921c250e1854b367f69f1fc673feda2d21bd632c`
- Lifecycle-start commit: `2f4980ef94c273641010a9abd83208a2d63f2ead`
- Access date: 2026-09-11 UTC

## Reconciliation and selection

The latest main plan, Phase 1 status, Council roster, Council skill and operations contract were read at blobs `7e167ace4db01204fe509c30a4baa36e38fe3f67`, `fbfc86a584516c73e4651127fc6fae650c4a107e`, `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`, `a21d362b720a01311fe179d68e4fab57f81f2873` and `f8ba29947361f087cc5e63eb625c1c6b97ceaa3a`. Team-backlog blob: `c5355c058b50aeb3696fd3ad6d59214516341025`.

The pre-cycle state had 78 completed, 23 queued, 3 failed and 0 running tasks. No stale running task existed. `particle_nuclear_atomic::synthesizer` remains dependency-blocked by its preserved failed reproducibility review. Three dependency-ready tasks with disjoint ownership were actually instantiated:

| Task | Runtime | Run ID | Started |
|---|---|---|---|
| `phase1-initial/scientific_computing::synthesizer` | `/root/scicomp_synth_c28` | `20260911T115730Z-scicomp-synth` | `2026-09-11T11:57:30.647Z` |
| `phase1-initial/fabrication_robotics_control::skeptic_red_team` | `/root/fabrication_skeptic_c28` | `20260911T115730Z-fabrication-skeptic` | `2026-09-11T11:57:30.647Z` |
| `phase1-initial/metrology_verification::computational_scientist` | `/root/metrology_compute_c28` | `20260911T115730Z-metrology-compute` | `2026-09-11T11:57:30.647Z` |

All three task-scoped runtimes returned terminal outputs. No physical, HIL, device-control, service, credential, permission, paid-API or external-contact action occurred.

## Results

### Scientific Computing synthesizer

Decision: **REJECT contract freeze; Phase 1 IN PROGRESS; Mahesh DIGITAL_ONLY.**

The role synthesized Cycles 25–27 without erasing negative results. Current interfaces remain 13/30 pass and 17/30 gap cases. A bounded candidate contract now specifies immutable attempts, `queued -> running -> completed|failed|interrupted`, transactional CAS, service-clock leases, monotonic fencing, stale-attempt closure, duplicate-detecting JSON, a restricted JCS profile, exact repository/source/tool/runtime/input/output bindings, typed result/tolerance/uncertainty structures, self-asserted versus authenticated provenance, and distinct Vishnu/Mahesh outcomes.

Candidate checks were **23/23 PASS with four explicit blocked gates**. A disposable SQLite concurrency model admitted exactly one of eight competing claims, rejected seven conflicts, changed zero rows for a stale completion and accepted the current fenced completion. This is measured local software behavior for the candidate only; it is not an integrated durable-backend proof.

Blocked IDs `SC28-BLOCK-001..004`: executable Draft 2020-12 Format-Assertion, official RFC 8785 conformance in two runtimes, integrated durable-backend race/crash testing, and authenticated in-toto/DSSE provenance. Other open blockers include uncertainty propagation, functional Vishnu/Mahesh integration, a green exact-head suite and independent authenticated benchmark replay.

### Fabrication/Robotics/Control skeptic-red-team

Decision: **FAIL CLOSED; blueprint may remain inert data only; physical/HIL blocked.**

The current Mahesh interface ran 10 cases with **1 expected behavior and 9 unsafe accepts**. Current Vishnu remained non-discriminating. The Cycle 26 detached candidate replayed its own **20/20** expectations, while the Cycle 27 matrix reproduced **12 unsafe accepts in 15 cases**.

The new Cycle 28 adversarial matrix ran **35 cases: 9 behaved as expected and 26 were unsafe accepts**, preserved as `UA-C28-001..026`. Category results were parser ambiguity 3/4 unsafe, replay/freshness 4/5, capability routing 3/4, receipts 3/4, finite values/units 5/6, isolation/fail-safe 4/5 and physical escalation 4/5. Results and CSV were byte-identical over two runs; semantic digest `63d1adc49ad45812f20c329f14192879303f801181f37d539f591e0fbab25d9a`.

Assumptions `ASM-C28-001..006`, contradictions `CTR-C28-001..004`, four alternative hypotheses and their falsifiers are preserved. The leading finding may be reconsidered for local simulation only after integrated raw-byte rejection, authenticated/closed registry loading, observed device/network isolation and real receipt issuance/replay controls pass. Simulation evidence can never by itself authorize physical progression.

### Metrology/Verification computational scientist

Decision: **REJECT contract freeze and phase promotion; Vishnu REJECT; Mahesh DIGITAL_ONLY.**

The water ledger was independently recomputed:

- hydrogen and oxygen atom residuals: `0`, `0`
- input mass: `18.01528 g`
- water formula mass: `18.0153 g`
- rounding residual: `+0.00002 g`
- system enthalpy change: `-285.830 kJ` for the stipulated one-mole endpoint
- heat to surroundings: `+285.830 kJ`
- minimum electricity and upstream energy: `null`, `null`
- isotope identity: `UNRESOLVED`

The repository CLI output was byte-identical to the stored golden at SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`. A separate standard-library semantic harness rejected all 23 invalid mutations (**23/23 PASS**). This validates the independent harness, not the repository candidate schema.

The current acceptance matrix independently remained **6 PASS, 6 PARTIAL, 8 FAIL and 3 NOT_APPLICABLE**; 14 freeze-required criteria are not PASS. Ten schema gaps remain around unit/sign closure, complete uncertainty, covariance validity, decision intervals/guard bands/risk, tool/runtime binding, source-byte verification, class-kind constraints, fail-closed unknowns and conditional gates.

The result separates evaluated reference data, historical primary measurement, local analytical output, nonexistent solver output and nonexistent physical-sample measurement. No calibration, traceability, physical production, minimum-electricity or upstream-energy claim was inferred.

## Primary and authoritative sources

All were accessed 2026-09-11 UTC. Exact claims, versions/sections, grades and limitations are preserved in the raw evidence ledgers.

Scientific Computing:

- etcd v3.6 API guarantees and reference: https://etcd.io/docs/v3.6/learning/api_guarantees/ and https://etcd.io/docs/v3.6/dev-guide/api_reference_v3/
- PostgreSQL 18 transaction isolation and explicit locking: https://www.postgresql.org/docs/18/transaction-iso.html and https://www.postgresql.org/docs/18/explicit-locking.html
- RFC 9562 UUIDs: https://www.rfc-editor.org/rfc/rfc9562.html
- RFC 8785 JCS, JSON Schema 2020-12, SLSA v1.2, in-toto v1.2/DSSE, OCI v1.1.1, Git object-format documentation, W3C PROV-O and JCGM 100 remain inherited source context.

Fabrication/control:

- NIST SP 800-82 Rev. 3: https://doi.org/10.6028/NIST.SP.800-82r3
- IEC 62061:2021 + AMD1:2024 public scope: https://webstore.iec.ch/en/publication/59927
- ISO 12100:2010 official page: https://www.iso.org/standard/51528.html
- RFC 8785: https://www.rfc-editor.org/rfc/rfc8785.html
- NIST IR 8387: https://doi.org/10.6028/NIST.IR.8387

Metrology:

- BIPM JCGM publication register: https://www.bipm.org/en/committees/jc/jcgm/publications
- JCGM 100:2008 and Amendment 1:2026: https://doi.org/10.59161/JCGM100-2008E
- JCGM 106:2012: https://doi.org/10.59161/JCGM106-2012
- JCGM 200:2012: https://doi.org/10.59161/JCGM200-2012
- NIST Technical Note 1297: https://www.nist.gov/pml/nist-technical-note-1297
- NIST metrological traceability policy: https://www.nist.gov/calibrations/traceability
- NIST Chemistry WebBook water record: https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2
- NBS primary calorimetry: https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf

Limits: public standard pages do not establish compliance or certification; a syntactically valid identifier/digest is not authentication; deterministic tolerance is not measurement uncertainty; SLSA/in-toto shapes require an external signer-builder trust policy; source response bytes were not exposed and their content hashes remain `null`.

## Tests and artifacts

- Scientific Computing candidate: **23/23 PASS, 4 blocked**; disposable SQLite race: 1/8 claim success, 7 conflicts; focused repository tests **33/33 PASS**.
- Fabrication current: **1/10 expected, 9 unsafe**; Cycle 26 candidate replay **20/20**; Cycle 27 replay **3/15 expected, 12 unsafe**; Cycle 28 **9/35 expected, 26 unsafe**.
- Metrology semantic harness: **23/23 PASS**; water tests **13/13 PASS**; council lifecycle/integrity **24/24 PASS**.
- Required full repository gate remains not green on the unchanged head: **80 collected, 79 pass, 1 import error**, `ModuleNotFoundError: No module named 'fastapi'`.
- `jsonschema` was also unavailable; it was not installed. The local bounded snapshot lacks `.git`; prior authenticated source context is retained without claiming local checkout identity.
- All 26 returned files total **451,763 bytes**. Their three `SHA256SUMS` manifests verified every listed file.

Key report SHA-256 values:

- Scientific Computing: `0458c64b72dda4af856d33bb64f8dc127ccb04cc27b30d22260fd7f107dcc369`
- Fabrication: `8d0194081e0b09e3cdd93ac8d79045b6e318ebc0f110648ae37f0cbfa11411cc`
- Metrology: `13b8652931be00080a024905aa8e4618786cc6a75543f4bf57a1b2e5cbd16989`

## Gates and next work

- Vishnu: **REJECT_CONTRACT_FREEZE**
- Mahesh: **DIGITAL_ONLY / physical and HIL progression blocked**
- Phase 1: **IN PROGRESS**
- Expected terminal state: **81 completed, 20 queued, 3 failed, 0 running**

Next dependency-ready work: Fabrication literature and reproducibility reviews, Metrology digital experimental/literature progression, then eligible synthesis. Highest-value implementation remains a separately reviewed patch for typed lifecycle/evidence/measurement contracts, raw-byte parsing, authenticated provenance, durable CAS/leases/fencing, uncertainty/decision rules and fail-closed Vishnu/Mahesh gates.
