# Cycle 27 — Scientific Computing sources, fabrication digital experiment, and metrology contract

- Cycle ID: `20260911T105553Z`
- Scope: one bounded Council cycle; digital analysis only
- Main commit: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Draft PR head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Pre-cycle state blob: `d900151d58d55056211a6bab653c2ea024968410`
- Running-state blob: `91c5b2f07cb7e55c04194db0d3caf7e96d13b0fe`
- Lifecycle-start commit: `06db8a96d1e7f10f751a7991085b66078a4c8a3d`
- Access date: 2026-09-11 UTC

## Reconciliation and selection

The latest main plan, Phase 1 status, Council roster, Council skill and operations contract were read. Their blobs remained `7e167ace4db01204fe509c30a4baa36e38fe3f67`, `fbfc86a584516c73e4651127fc6fae650c4a107e`, `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`, `a21d362b720a01311fe179d68e4fab57f81f2873` and `f8ba29947361f087cc5e63eb625c1c6b97ceaa3a`. Backlog blob: `c5355c058b50aeb3696fd3ad6d59214516341025`.

No stale running task existed. `particle_nuclear_atomic::synthesizer` remains blocked by its preserved failed reproducibility run. The oldest dependency-ready roles selected with disjoint ownership were:

| Task | Runtime | Run ID | Started |
|---|---|---|---|
| `phase1-initial/scientific_computing::literature_reviewer` | `/root/scicomp_literature_c27` | `20260911T105756Z-scicomp-literature` | `2026-09-11T10:57:56.282Z` |
| `phase1-initial/fabrication_robotics_control::experimentalist` | `/root/fabrication_experimental_c27` | `20260911T105756Z-fabrication-experimental` | `2026-09-11T10:57:56.282Z` |
| `phase1-initial/metrology_verification::theorist` | `/root/metrology_theory_c27` | `20260911T105756Z-metrology-theory` | `2026-09-11T10:57:56.282Z` |

Correction record: the first summary commit contained transcription-only run identifiers ending in `100553Z` and timestamp `10:05:53.790Z`. CAS verification against running-state blob `91c5b2f07cb7e55c04194db0d3caf7e96d13b0fe` rejected propagation. The authoritative runtime identities are the `105756Z` IDs in the table and start `2026-09-11T10:57:56.282Z`; no task state was completed under the erroneous identifiers. All three actual task-scoped runtimes returned outputs. No physical, HIL, device, network-control, paid-service, external-contact, credential or permission action occurred.

## Results

### Scientific Computing literature reviewer

Decision: **Vishnu freeze REJECT; Mahesh DIGITAL_ONLY.**

The reviewer mapped **17 material requirements to 14 primary specifications** and preserved three assumptions, six contradictions, three dissent records and six falsification conditions.

Decisive findings:

1. JSON Schema Draft 2020-12 treats `format` as annotation unless Format-Assertion or an equivalent semantic validator is enabled; URI and date-time strings are not fail-closed merely because a schema declares a format.
2. in-toto v1.2 requires unknown framework fields to be ignored unless the predicate defines otherwise. Recursive closure must therefore be scoped to a versioned Project-Om predicate, not applied incompatibly across generic Statement/Envelope layers.
3. SLSA v1.2 dependency completeness remains best effort through Build L3. Exact dependency-set completeness is a stronger Project-Om policy and must be tested as such.
4. Git SHA-1 object identity cannot be the sole trust anchor; content/attestation verification and configured signer-builder trust remain required.
5. JCGM/GUM uncertainty propagation, covariance and coverage are not supplied by shallow uncertainty fields.
6. Durable CAS, leases, fencing, stale recovery, error taxonomy, tolerance formulae and receipt shape are Project-Om policies requiring backend-specific concurrency and regression proof.

Local matrix syntax, cross-references and unique IDs passed. Prior Cycle 25/26 SHA256 manifests passed when verified from their correct directory roots. The initial parent-directory checks failed because of relative-path resolution and were preserved; the corrected checks passed. `jsonschema` was unavailable and was not installed.

Stable blockers: `CTR-SC-C27-001` through `CTR-SC-C27-006`.

### Fabrication experimentalist — digital experiment only

Decision: **REJECT_CONTRACT_FREEZE; Mahesh DIGITAL_ONLY.**

Current exact-head replay remained: Mahesh **8 run, 1 expected, 7 unsafe accepts**; Vishnu non-discriminating. The Cycle 26 candidate replay reproduced **20/20 PASS**.

An expanded digital-only matrix then ran **15 cases: 3 passed and 12 unsafe accepts**. The candidate incorrectly allowed cases involving duplicate JSON keys, OT aliases, stale envelopes, revision rollback, nonce replay, confused-deputy capability routing, unsigned/unbound receipts, unsupported units, NaN, contradictory isolation declarations and unknown fail-safe state. Both runs were byte-identical at SHA-256 `aef2afa3eff5f6c42080099fd163536fa987249f6d02936f0c73e0d47826419a`.

These are measured local software outputs over synthetic fixtures. They are not physical experimentation, safety certification or authorization.

Stable blockers: `CTR-FAB-C27-CURRENT-001`, `CTR-FAB-C27-CANDIDATE-001`, `CTR-FAB-C27-REPLAY-001` and `CTR-FAB-C27-GATES-001`.

Falsification condition: production parsing must reject all expanded cases before routing, enforce signed/bound/fresh receipts, durable nonce/revision replay protection, finite/unit-aware values, capability separation and a known fail-safe state, then pass exact-head independent review.

### Metrology theorist

Decision: **REJECT_CONTRACT_FREEZE; Mahesh DIGITAL_ONLY.**

The water ledger was independently recomputed:

- hydrogen and oxygen atom residuals: `0`
- input mass: `18.01528 g`
- water formula mass: `18.0153 g`
- rounding residual: `+0.00002 g`
- system enthalpy change: `-285.830 kJ mol-1`
- heat to surroundings: `+285.830 kJ mol-1`
- isotope identity: `UNRESOLVED`
- minimum electricity and upstream energy: `null`

Focused water tests were **13/13 PASS**, and the CLI payload was byte-identical to the stored golden. This verifies deterministic analytical arithmetic, not a physical sample or production event.

The proposed measurement acceptance audit covered **23 criteria: 6 PASS, 6 PARTIAL, 8 FAIL and 3 N/A**. All eight failures are freeze-required. Critical gaps are missing source-byte hashes, missing exact-head Git/evaluator/dependency/environment binding, incomplete uncertainty/coverage/covariance, no JCGM-106 decision rule or guard band, no enforced separation of evaluated reference, primary measurement, analytical/model output and physical-sample result, plus the unresolved full repository gate. The candidate schema parsed as JSON; meta-validation was blocked by missing `jsonschema`.

Stable blockers: `CTR-MET-C27-SOURCE-BYTES-001`, `CTR-MET-C27-PROVENANCE-001`, `CTR-MET-C27-UNCERTAINTY-001`, `CTR-MET-C27-DECISION-001`, `CTR-MET-C27-CLASS-001` and `CTR-MET-C27-GATE-001`.

## Primary/authoritative sources

Accessed 2026-09-11 UTC. Exact versions/sections and limitations are preserved in the raw claim-source matrices.

- RFC 8785 JSON Canonicalization Scheme: https://www.rfc-editor.org/rfc/rfc8785.html
- RFC 8259 JSON: https://www.rfc-editor.org/rfc/rfc8259.html
- RFC 3339 timestamps: https://www.rfc-editor.org/rfc/rfc3339.html
- JSON Schema Draft 2020-12 Core/Validation: https://json-schema.org/draft/2020-12/
- SLSA Build Provenance v1.2: https://slsa.dev/spec/v1.2/build-provenance
- in-toto Attestation Framework v1.2: https://github.com/in-toto/attestation/tree/main/spec
- DSSE v1.0.2: https://github.com/secure-systems-lab/dsse
- OCI Image Spec v1.1.1: https://github.com/opencontainers/image-spec
- NIST FIPS 180-4 Update 1: https://csrc.nist.gov/pubs/fips/180-4/upd1/final
- BIPM JCGM publications: https://www.bipm.org/en/committees/jc/jcgm/publications
- JCGM 100:2008: https://doi.org/10.59161/JCGM100-2008E
- JCGM 106:2012: https://doi.org/10.59161/JCGM106-2012
- JCGM 200:2012: https://doi.org/10.59161/JCGM200-2012
- NIST metrological traceability policy: https://www.nist.gov/calibrations/traceability
- NIST Chemistry WebBook water record: https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2
- NBS primary calorimetry report: https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf
- NIST SP 800-82 Rev. 3: https://doi.org/10.6028/NIST.SP.800-82r3
- NASA-STD-7009B: https://standards.nasa.gov/standard/nasa/nasa-std-7009
- ISO 12100 official page: https://www.iso.org/standard/51528.html
- IEC 62061 official page: https://webstore.iec.ch/en/publication/59927

Source-byte digests were not available from the browsing surface and remain `null`; no digest was fabricated. Public abstracts/pages do not establish compliance, certification or site-specific fitness.

## Tests, artifacts and gates

- Scientific Computing source/matrix checks: PASS after corrected directory-relative invocation.
- Fabrication current replay: **1/8 expected; 7 unsafe accepts**.
- Fabrication prior candidate replay: **20/20 PASS**.
- Fabrication expanded matrix: **3/15 pass; 12 unsafe accepts**; byte-stable rerun.
- Water tests: **13/13 PASS**; CLI/golden exact match.
- Full repository gate remains not green from the unchanged head: **79 pass + 1 import error**, `ModuleNotFoundError: No module named 'fastapi'`.
- No CI success is claimed for this cycle.

All 14 returned artifacts, totaling 153,375 bytes, are preserved under `research/operations/cycles/20260911T105553Z-cycle27-artifacts/`. Key report SHA-256 values:

- Scientific Computing: `48b3662a82702d90a8833e3fe5d96eff5042d8e8f3004a7c31b094b6013e93d1`
- Fabrication: `f966df2cc3e395c11ceadd0e894ee3c558c61ad7270fb550fbd185d6122da1c5`
- Metrology: `8d032d466f50af1a16588e8168880a871e274a6ea12634759a9402f07c906f74`

- Vishnu: **REJECT_CONTRACT_FREEZE**
- Mahesh: **DIGITAL_ONLY**
- Phase 1: **IN PROGRESS**
- Expected terminal state: **78 completed, 23 queued, 3 failed, 0 running**

Next dependency-ready work: Scientific Computing synthesis, Fabrication literature/skeptic progression, and Metrology computational validation or the next oldest Safety/Epistemology role. Highest-value code work remains a separately reviewed production implementation of typed evidence/execution/measurement contracts plus the preserved regression matrices.
