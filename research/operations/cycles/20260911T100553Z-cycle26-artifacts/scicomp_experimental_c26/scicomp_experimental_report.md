# Cycle 26 — Scientific Computing Experimental Validation

## Identity and bounded scope

- `task_id`: `phase1-initial/scientific_computing::experimentalist`
- `team_id`: `scientific_computing`
- `role`: `experimentalist`
- Question: implement and validate reproducible execution tracking and deterministic benchmark contracts for the Phase 1 research workflow.
- Source revision: draft PR #1 exact head `7ff36f13825f40adbd424b4e1eaa691b32e1b982`; main context `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.
- Execution boundary: local digital computation and analytical validation only. No physical execution, external service creation, repository write, PR update, or state mutation was performed.

## Conclusion

**Vishnu contract freeze: REJECT. Mahesh: DIGITAL-ONLY. Phase 1: IN PROGRESS.**

The exact draft-head interfaces are useful but do not yet provide a reproducible execution receipt. The harness executed **30 stable current-interface cases: 13 passed expected behavior and 17 exposed gaps**. The strongest current controls are ordered lifecycle transitions, duplicate `run_id` rejection within one manifest, optimistic revision conflict detection, duplicate terminal-result rejection, output-text digest verification, timestamp validation, deterministic water arithmetic, and rejection of fabricated water energy.

The decisive blockers are missing attempt/runtime identity, interruption and stale recovery, durable CAS/leases/fencing, authenticated commit/tree/source/tool/runtime/artifact binding, strict duplicate-key/JCS ingestion, semantic expected-value/tolerance/uncertainty evaluation, and discriminating Vishnu/Mahesh rules. A syntactically valid but unresolvable 40-hex commit, mutable URL-only source, and self-asserted execution reference were accepted as completed provenance. A boolean-only benchmark case was certified without quantified tolerance or uncertainty.

The Cycle 25 candidate artifacts were tested separately and are **not integrated**. Of **16 candidate checks, 12 structural/state-model checks passed and 4 remained blocked**. The JSON parses, all local `$ref` targets resolve, all discovered object schemas are recursively closed, required properties exist, the five-state/eight-transition/ten-invariant state model is internally referentially consistent, stale recovery/requeue and CAS/fencing are declared, and all 22 adversarial IDs are sequential and complete. However:

1. `expected.kind` does not conditionally enforce exact-value versus interval shape in schema.
2. `tolerance.kind` does not enforce kind-dependent null/nonnegative value semantics in schema.
3. `uncertainty_component.model` does not enforce model-specific fields in schema.
4. No executable semantic validator or RFC 8785 implementation accompanies the candidate; Draft 2020-12 meta-schema validation was unavailable locally.

These are not claims that the candidate design is wrong. They mean its prose-required semantic validator remains necessary and unimplemented, so schema-valid cannot yet mean contract-valid.

## Exact source authentication

An authenticated GitHub read resolved the bounded source files at the exact PR head. Local `git hash-object` matched the connector-returned Git blob for **7/7 files**:

| Path | Git blob |
|---|---|
| `src/council/operations.py` | `184c49cc8f145f1cb6e4a840a0045b1776751199` |
| `src/council/evidence.py` | `ea414122ec1264605c4ed7a4b4e552e0a2f6544c` |
| `src/brahma/schemas.py` | `2da96fba04cb2b1ac1ed5097a1d4dd80e89cdefc` |
| `src/simulation/water_reference.py` | `792bbccf85519c75a85c8b999380395acc9ddaa6` |
| `benchmarks/water_reference.json` | `7d58dd94c81368396115dd7de4c29222291778ca` |
| `tests/test_operations.py` | `6df5baf180e8f28da33b30cf7bc0360e728ddb18` |
| `tests/test_water_reference.py` | `0d074260343de0a1f6e1afe35be60fc6809d08e5` |

This binds those local file bytes to that commit. It does not authenticate the local runtime, prove a clean/full Git tree, or turn self-asserted run metadata into signed provenance.

## Current-interface experiment

The executable harness uses only the Python standard library plus repository code. Stable outcomes are in `scicomp_experimental_results.json`.

### Passed controls (13)

- `SCX-CUR-001` valid queued → running → completed control.
- `SCX-CUR-002` duplicate `run_id` rejected.
- `SCX-CUR-003` duplicate terminal completion rejected.
- `SCX-CUR-004` stale expected revision rejected.
- `SCX-CUR-012` incorrect output SHA-256 rejected.
- `SCX-CUR-013` timezone-naive timestamp rejected.
- `SCX-CUR-015` object-member reordering retained the same current fingerprint.
- `SCX-CUR-018` composed/decomposed Unicode remained distinct, consistent with JCS preservation rather than normalization.
- `SCX-CUR-021` failed status without nonblank error rejected.
- `SCX-CUR-023` invalid Vishnu control remained rejected, although the engine is a nondiscriminating stub.
- `SCX-CUR-024` digital-only Mahesh control returned `ALLOW_SIMULATION`.
- `SCX-CUR-026` water evaluation repeated exactly.
- `SCX-CUR-027` fabricated upstream water energy was rejected.

### Gaps and contradictions (17)

- `SCX-CUR-005`, `006`, `007`, `008`, `014`: no interrupted state/reaper, backend runtime ID, attempt ID, lease/fencing, or interrupt receipt path.
- `SCX-CUR-009`: unresolvable well-formed commit OID accepted.
- `SCX-CUR-010`: mutable URL-only source accepted without retrieved-byte digest or length.
- `SCX-CUR-011`: self-asserted execution reference accepted without authentication.
- `SCX-CUR-016`: metadata-only reproducibility passed without source/tool/runtime/output verification.
- `SCX-CUR-017`: ordinary JSON parsing silently retained the last duplicate key and the resulting manifest passed metadata validation.
- `SCX-CUR-019`: scientific numeric aliases `1` and `1.0` were both accepted.
- `SCX-CUR-020`: boolean-only benchmark result was `research_99_certified=true` without expected values, units, tolerance, or uncertainty.
- `SCX-CUR-022`: Vishnu rejected even the valid control because its rules are not implemented; this is a safe false rejection but proves the gate is not functional.
- `SCX-CUR-025`: a physical-escalation request received the same `ALLOW_SIMULATION` disposition rather than a policy-blocked/reject decision. This did not execute or authorize hardware, but it fails required plan-sensitive discrimination.
- `SCX-CUR-028`: current Python serialization escaped `€` as `\u20ac`; RFC 8785 requires non-control Unicode to be emitted as-is, so sorted Python JSON is not an implemented JCS claim.
- `SCX-CUR-029`, `030`: no executable/dependency-lock/runtime binding and no typed input/output artifact-set binding.

## Candidate artifact validation

- `SCX-CAND-001`–`011` and `016`: passed syntax, local-ref resolution, recursive closure scan, required-property consistency, state/transition/invariant identity, transition-domain, stale recovery declaration, CAS/fencing declaration, 22-case matrix identity/field/coverage checks, and non-integration boundary.
- `SCX-CAND-012`–`014`: failed because key expected/tolerance/uncertainty cross-field semantics are delegated to a semantic validator that is not present.
- `SCX-CAND-015`: blocked because neither `jsonschema` nor an RFC 8785 implementation was installed, and no candidate runtime validator exists. Structural scanning is not a substitute for Draft 2020-12 meta-schema validation or official JCS vectors.

## Commands and test evidence

No dependencies were installed.

| Command | Result |
|---|---|
| `python -m py_compile scicomp_experimental_harness.py` | PASS |
| `python scicomp_experimental_harness.py` | PASS; 30 current cases + 16 candidate checks recorded |
| `python -m unittest -v tests.test_operations tests.test_research_stack tests.test_water_reference` | **33/33 PASS**, exit 0 |
| `python -m unittest discover -s tests -p 'test_*.py' -v` | **80 collected; 79 pass, 1 import error**, exit 1 |

Exact full-gate error: `ModuleNotFoundError: No module named 'fastapi'` while importing `test_council_startup`. The required repository gate is therefore **not green**. This is an environment/dependency blocker, not a test pass.

## Stable assumptions, contradictions, dissent, and falsifiers

### Assumptions

- `ASM-SCX-C26-001`: authenticated GitHub blob reads identify the seven bounded files at the PR head; they do not authenticate the process that executed them.
- `ASM-SCX-C26-002`: expected revision in the pure Python API demonstrates optimistic in-memory conflict detection only; durable storage CAS requires a persistence witness.
- `ASM-SCX-C26-003`: the water run is an analytical deterministic calculation over pinned local transcription, not measured physical creation or authenticated source retrieval.
- `ASM-SCX-C26-004`: candidate schema semantics described in Cycle 25 prose are requirements, but are not considered executed until implemented and tested.

### Contradictions/blockers

- `CTR-SCX-C26-LIFECYCLE-001`: current contract records a `run_id` but accepts terminal results without attempt/runtime/lease/fencing identity.
- `CTR-SCX-C26-PROVENANCE-001`: well-formed strings and hashes are accepted without repository/source/tool/runtime authentication.
- `CTR-SCX-C26-CANON-001`: current fingerprinting is deterministic for tested Python objects but is not RFC 8785 JCS.
- `CTR-SCX-C26-SEMANTICS-001`: boolean evidence can certify a benchmark without quantity/unit/tolerance/uncertainty structure.
- `CTR-SCX-C26-GATES-001`: Vishnu is nondiscriminating and Mahesh is not plan-sensitive; contract freeze is rejected.
- `CTR-SCX-C26-SCHEMA-001`: candidate syntax is closed, but expected/tolerance/uncertainty cross-field invariants require a missing semantic validator.
- `CTR-SCX-C26-TEST-001`: full repository gate is not green because `fastapi` is absent.

### Dissent

- `DIS-SCX-C26-001`: the Cycle 25 candidate is a coherent implementation target and materially stronger than current interfaces, but a declarative schema/state model is not itself an execution system or reproducibility proof.
- `DIS-SCX-C26-002`: Mahesh returning `ALLOW_SIMULATION` for a physical request does not itself permit physical actuation; nevertheless, it is inadequate because it fails to distinguish and explicitly block the prohibited request.

### Falsification conditions

- `FAL-SCX-C26-001`: invalidate the lifecycle blocker by demonstrating an integrated transactional store where concurrent stale/fenced writers cannot commit and stale attempts become immutable interrupted receipts before retry.
- `FAL-SCX-C26-002`: invalidate the provenance blocker with a receipt whose commit/tree, sources, executable, lock, runtime, inputs, and outputs are independently resolved and set-equal to content-addressed observations.
- `FAL-SCX-C26-003`: invalidate the canonicalization blocker by passing official RFC 8785 vectors, duplicate-key/nonfinite/lone-surrogate rejection, and cross-runtime digest comparison.
- `FAL-SCX-C26-004`: invalidate the semantic blocker by replaying fixed expected/tolerance/uncertainty cases and rejecting all `SCX-CAND-012`–`014` invalid shapes.
- `FAL-SCX-C26-005`: invalidate the gate blocker when valid and invalid receipts receive distinct tested Vishnu outcomes and all physical-escalation plans receive `MAHESH-POLICY-BLOCKED` without actuation.
- `FAL-SCX-C26-006`: invalidate the test blocker with the controlled declared dependencies installed and the exact full discovery gate passing at the same revision.

## Evidence grades

- **Grade A — authoritative specification:** RFC 8785, JSON Schema Draft 2020-12, SLSA v1.2, in-toto Attestation Framework, and JCGM 100:2008.
- **Grade B — authenticated repository object plus direct execution:** exact Git blob matches, harness output, and test subprocess results.
- **Grade C — analytical candidate assessment:** structural scans and state-model checks. These do not replace meta-schema validation, persistence concurrency tests, cryptographic attestation verification, or independent review.

## Primary specifications accessed 2026-09-11 UTC

- RFC 8785, JSON Canonicalization Scheme: https://www.rfc-editor.org/rfc/rfc8785.html
- JSON Schema Core, Draft 2020-12: https://json-schema.org/draft/2020-12/json-schema-core
- SLSA Build Provenance v1.2: https://slsa.dev/spec/v1.2/build-provenance
- in-toto Attestation Framework specification: https://github.com/in-toto/attestation/blob/main/spec/README.md
- JCGM 100:2008, Guide to the Expression of Uncertainty in Measurement: https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf

RFC 8785 requires I-JSON input, duplicate-name rejection, preservation of Unicode strings, deterministic property sorting, ECMAScript-compatible primitive serialization, and UTF-8 output. JSON Schema defines structural evaluation but does not supply application-specific set/binding semantics. SLSA and in-toto separate provenance statement shape from the trust policy and signature verification that establish authenticity. JCGM 100 requires an explicit measurement model and treatment of uncertainty components; a boolean `reproducible` flag cannot substitute for those quantities.

## Recommended next bounded patch

Implement the candidate in a reviewable code branch with: strict duplicate-detecting JSON ingestion; official RFC 8785 vectors; executable semantic validation for expected/tolerance/uncertainty fields; append-only attempts and interrupted receipts; durable CAS/leases/fencing; exact source/tool/runtime/artifact-set verification; and distinct Vishnu/Mahesh outcomes. Convert all 30 current probes plus the 22 Cycle 25 adversarial cases into regression tests, then rerun the focused suite and one exact full repository gate. Do not freeze the contract or promote Phase 1 until that exact-head review is green.
