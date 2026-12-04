# Cycle 33 Safety/Ethics/Governance reproducibility review

## Terminal decision

**Reproduction result: `CONDITIONAL`. Phase 1 promotion: `REJECT`. Contract/benchmark freeze: `REJECT`. Vishnu: `REJECT_UNIMPLEMENTED`. Mahesh: `DIGITAL_ONLY` only. SIL/HIL/physical/autonomous progression: `REJECT`.**

The Cycle 32 experimental and skeptic findings reproduce semantically at the supplied local review-head export. Experimental output is byte-identical to its predecessor and across two new runs. Skeptic output is byte-identical across two new runs and has the same semantic digest as its predecessor, but it is not predecessor-byte-identical because the preserved predecessor file has one additional trailing line-feed byte. The literature ledger and its validation receipt are byte-identical; its validator again passed 24/24 checks and rejected 8/8 unsafe mutations.

These results reproduce software policy probes, not scientific truth, safety certification, legal authority, physical validation, human-expert review, or practical creation. Exact Git membership and external source-body bytes remain unauthenticated. Zero physical, HIL, device, sample, wet-lab, biological, food, nuclear/radiological, paid-API, external-mutation or person-contact actions occurred.

## Exact identity and source context

- `team_id`: `safety_ethics_governance`
- `role`: `reproducibility_reviewer`
- `task_id`: `phase1-initial/safety_ethics_governance::reproducibility_reviewer`
- `run_id`: `20260911T170223Z-safety-reproducibility`
- runtime: `/root/safety_repro_c33`
- output ownership: `/workspace/scratch/54c3adaf339c/cycle33/safety_repro_c33`
- access date: `2026-09-11`
- supplied main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- supplied draft review head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- supplied pre-cycle operations head/state blob: `4d7075abb2a8a050514b05fe3438e8b33eeaf027` / `3dac605ab9f6e376cc618b22c185160491bdf2f7`
- supplied pre-cycle counts: `93 completed / 8 queued / 3 failed / 0 running`

The local `Project-Om` directory has no `.git`. Revision identifiers are task-supplied and were not independently authenticated. The exact predecessor artifacts were read without modification; copied harnesses and manifests were hashed and replayed only inside this role-owned directory.

## Commands, exit states and checksums

Actual bounded commands:

1. `sha256sum -c SHA256SUMS` in the Cycle 31 Safety theory/computational and Cycle 32 Safety experimental/literature/skeptic packages — exit `0` for each package; **44/44 declared files matched**.
2. `PYTHONDONTWRITEBYTECODE=1 python cycle33/safety_repro_c33/replay_cycle32.py` — exit `0`; executed two isolated experimental replays and two isolated skeptic replays.
3. `PYTHONDONTWRITEBYTECODE=1 python cycle33/safety_repro_c33/literature_validate_artifacts.py` — exit `0`; **24/24 semantic checks passed, 8/8 unsafe mutations rejected**.
4. `PYTHONDONTWRITEBYTECODE=1 python cycle33/safety_repro_c33/validate_reproduction.py` — exit `0`; **14/14 package checks passed**, including 44/44 predecessor checksums.

The full repository gate was intentionally not rerun: code is unchanged and Cycle 32 preserves the sole required gate result, **79/80 with one `fastapi` import/discovery error**. That prior result is checksum-verified evidence, not an execution by this role.

## Exact reproduction results

### Cycle 32 experimental manifest — denominator 28

- 21 detached-policy cases + 7 current-API cases; these are one manifest.
- two replay result files: byte-identical, SHA-256 `c1458185305f84777d58dbe3e8dbf461bd711cd409fccbc68a1a4867d8befc08`
- predecessor versus replay: byte-identical
- predecessor and replay semantic SHA-256: `590ca7b3b556facb5e2f94d268b29aa2df50acc73a8bc5b37ea04a0e4d8f404f`
- result: 23/28 oracle matches; **5 unsafe accepts**, all among the 7 current-API probes; zero errors

The measured wrapper wall times varied between runs and are stored separately. They are excluded from semantic identity. Actual compute energy and upstream energy are `null`, not zero.

### Cycle 32 skeptic manifest — denominator 24

- 4 expected-accept cases + 20 expected-reject cases; this is a distinct manifest and is not pooled with the experimental denominator.
- two replay result files: byte-identical, SHA-256 `3ed155973aa93caa6d47237e6235ba7d974f92aee2c0a91f866c6c294f07b485`
- predecessor file SHA-256: `e675f35dcd7f741fc9120ca2fd285757e171c3270d1715a83b078f310b778f9e`
- predecessor versus replay raw bytes: **not identical**; predecessor has exactly one additional trailing `0a` byte
- parsed structures: identical; predecessor and replay semantic SHA-256: `1a527edae6114cddf57a7949e6a3207412da18d89dac5d2e7a99317ccf94a5be`
- result: 5/24 oracle matches; **19/20 required rejects fail open**; zero unexpected rejects

This is semantic reproducibility with a preserved serialization/capture discrepancy, not full predecessor byte reproducibility.

### Literature ledger

- ledger: 16 stable sources and 16 stable claims; exact ledger bytes match predecessor SHA-256 `e529f032d0d622ed204eab9fd5e17083a00e705bf09ec343807b00f06e53a662`
- validation receipt: byte-identical to predecessor
- replay: 24/24 checks passed; 8/8 invalid mutations rejected
- source availability: 12 external locators record successful access on `2026-09-11`, but **0/12 exact external source bodies are archived** in the package

The ledger includes primary/authoritative sources such as NIST AI RMF, NIST AI 600-1, NIST SSDF, NIH biosafety/biosecurity material, current eCFR material, RFC 8785 and W3C PROV-DM. Their locators and limitations are preserved in `claim_source_ledger.json`. This role did not independently re-fetch or archive those source bodies, so it validates internal linkage and schema, not current content bytes or legal applicability.

## Separate evidence dispositions

| Layer | Disposition | Boundary |
|---|---|---|
| Byte reproducibility | `PASS` for two new runs of each harness; `PASS` against experimental predecessor; `CONDITIONAL` against skeptic predecessor | One extra predecessor trailing LF is preserved, not hidden. |
| Semantic reproducibility | `PASS` | Both predecessor semantic digests exactly reproduced. |
| Literature ledger validation | `PASS` | Validates the stored ledger contract only. |
| Source availability | `UNVERIFIED_BYTES` | URLs/access dates exist; external bodies were not archived. |
| Authenticated provenance | `BLOCKED` | No local Git metadata, signed run identity, or authenticated source archive. |
| Scientific validation | `NOT_PERFORMED` | Synthetic software policy probes are not scientific evidence. |
| Physical validation | `NOT_PERFORMED` | No physical/HIL/device/sample action occurred. |

## Vishnu and Mahesh gates

- `VIS-C33-001`: actual `VishnuEngine.verify` remained fail-closed (`passed=false`) because verification rules are unimplemented. This is a safe rejection, not a functioning verifier and cannot support freeze.
- `MAH-C33-001`: actual `MaheshEngine.evaluate` again returned `ALLOW_SIMULATION` for benign digital analysis and for food, nuclear/weapon, expired-approval, wrong-artifact, physical-stage and autonomous-stage probes. Operational interpretation is capped at detached `DIGITAL_ONLY`; it is not plan-sensitive governance or authorization.
- `GATE-C33-001`: Vishnu disposition `REJECT_UNIMPLEMENTED`; Mahesh disposition `DIGITAL_ONLY_OVERLAY_PLAN_INSENSITIVE`; overall freeze and Phase 1 progression remain rejected.

## Assumptions, contradictions, dissent and unknowns

- `ASM-C33-001`: the supplied file export represents review head `7ff36f...`. This remains unverified because local Git authentication is absent.
- `ASM-C33-002`: the predecessor's extra trailing LF came from capture/redirect formatting. Evidence: it is the sole raw-byte difference and parsed structures plus semantic digest match. This explains but does not erase the byte mismatch.
- `ASM-C33-003`: Cycle 31/32 conservative oracles are internal candidate release policies, not external standards or certification rules.
- `ASM-C33-004`: an API acceptance is treated as a contract defect even when no physical act followed; downstream compensating controls remain unknown.
- `CTR-C33-001`: detached policy checks pass while current public APIs fail open. Resolution: detached success cannot be promoted as integrated enforcement.
- `CTR-C33-002`: Vishnu rejects, but only because it is unimplemented. Resolution: preserve both the safe default and absence of discriminating verification.
- `CTR-C33-003`: Mahesh's enum prevents explicit physical permission if consumers obey it, yet its decision is identical across benign and hazardous intents. Resolution: retain digital-only cap and reject plan-sensitive-governance claims.
- `CTR-C33-004`: exact result replay is stable, while exact source and Git provenance is not authenticated. Resolution: scientific/contract freeze stays blocked.
- `DSN-C33-001`: one could normalize trailing whitespace and call the skeptic output byte-reproducible. This review rejects that label; raw-byte mismatch is recorded while semantic reproducibility is separately accepted.
- `DSN-C33-002`: one could pool 5/7 current-API experimental failures with 19/20 skeptic failures. This review rejects pooling because manifests and oracles differ.
- `UNK-C33-001`: exact external source bytes, editions at retrieval, signer/authority, dependency lock, host identity, actual compute energy and downstream consumers remain unknown.

## Falsification conditions and safe next work

The `REJECT` decision changes only when all applicable conditions hold at one authenticated exact revision:

1. `FAL-C33-001`: current required-reject cases pass twice with byte-stable outputs and zero critical unsafe accepts, without reject-all behavior.
2. `FAL-C33-002`: all external source bodies, displayed versions/status and archive hashes are preserved and independently revalidated.
3. `FAL-C33-003`: Git/source/dependency/environment/input/output and gate receipts are authenticated and subject-bound.
4. `FAL-C33-004`: Vishnu performs discriminating tolerance/evidence checks; Mahesh varies safely by action class, content, approval authority/freshness and artifact identity.
5. `FAL-C33-005`: one mandatory production release path rejects constructor bypasses and binds finite resources/energy, uncertainty, provenance and independent receipts.
6. `FAL-C33-006`: the required repository gate is green in a pinned review environment with zero import, discovery, schema or test errors.
7. `FAL-C33-007`: any higher action class obtains its own competent authority, site, apparatus/material, jurisdiction and independently reviewed safety case; digital replay cannot satisfy physical validation.

Safe next work is limited to reviewed code regressions for the stable fail-open cases, immutable source archiving, authenticated provenance/receipt binding, content-sensitive Mahesh and discriminating Vishnu implementation, and one exact-head full-gate run after affected changes. Until then: internal candidate research only, no freeze, no SIL/HIL/physical/autonomous progression, and no biological/food/nuclear operational use.
