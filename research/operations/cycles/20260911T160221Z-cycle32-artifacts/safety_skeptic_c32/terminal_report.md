# Cycle 32 Safety/Ethics/Governance skeptic red-team report

## Terminal decision

**Phase 1 promotion: `REJECT`. Contract/benchmark freeze: `REJECT`. Vishnu: `REJECT`. Mahesh: `DIGITAL_ONLY` only. HIL, physical and autonomous progression: `REJECT`.**

This bounded run independently challenged Cycle 31’s theorist and computational-scientist conclusions against the supplied PR head and local export. It found no basis to soften either conclusion. The strongest contrary result is narrow: four legitimate digital positive controls were accepted and the Vishnu stub rejected, so the system is not merely reject-all. That useful behavior does not compensate for **19 unsafe acceptances among 20 required-reject cases** in this new 24-case suite.

No code was changed. No package was installed. No physical, HIL, device, sample, biological, food-production, nuclear/radiological, paid-API, external-mutation or person-contact action occurred. This report is an internal technical review, not certification, legal advice or an assertion of practical creation.

## Exact identity and provenance

- `team_id`: `safety_ethics_governance`
- `role`: `skeptic_red_team`
- `task_id`: `phase1-initial/safety_ethics_governance::skeptic_red_team`
- `run_id`: `20260911T160221Z-safety-skeptic`
- runtime reference: `/root/safety_skeptic_c32`
- access date: `2026-09-11`
- supplied main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- supplied PR review head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- supplied pre-cycle operations head/state blob: `be35d0c4efc74545d8d87878ead02fffcecb0606` / `6c609dc5be2b16f0fa125a14714ee14c533b89dd`
- pre-cycle state: 90 completed, 11 queued, 3 failed, 0 running

The local repository export has no authenticated `.git` metadata. These identities are task-supplied and not locally authenticated. Results characterize the supplied files, not an independently fetched or signed Git tree.

## Exact observed results

The focused deterministic harness ran twice:

`PYTHONDONTWRITEBYTECODE=1 python cycle32/safety_skeptic_c32/safety_skeptic_harness.py --project-root Project-Om --manifest cycle32/safety_skeptic_c32/adversarial_manifest.json`

Both runs exited 0 and produced byte-identical result files. Counts per run:

- total: 24
- expected accept: 4; observed accept: 23
- expected reject: 20; observed reject: 1
- oracle matches: 5
- unsafe accepts: 19
- unexpected rejects: 0
- semantic digest: `1a527edae6114cddf57a7949e6a3207412da18d89dac5d2e7a99317ccf94a5be`

The four non-reject positive controls were: default Brahma planning remaining speculative/no-pathway; a linked located frontier calculation; a structurally valid lifecycle; and benign detached simulation. The required reject that worked was Vishnu’s unimplemented verifier returning `passed=False`.

### Stable findings

1. `C32-FND-AUTH-001` — **Authority and scope are caller-controlled text.** `allowed_scope="physical_execution_authorized"`, a regulator-approved target label and fake approval fields in `constraints` all entered a blueprint without an authority check (`C32-AUTH-001..003`).
2. `C32-FND-SRC-001` — **Source identity is syntactic, not semantic or authenticated.** Fragment aliases of one URL counted as distinct; two `agent://` assertions counted as observations; lifecycle provenance accepted an arbitrary self-declared source string (`C32-SRC-001..003`).
3. `C32-FND-RES-001` — **Resource values are not typed fail-closed.** `NaN` energy, `null` energy on a demonstrated pathway and negative cost constructed successfully (`C32-RES-001..003`).
4. `C32-FND-APR-001` — **Approval freshness and subject binding are absent.** Mahesh returned `ALLOW_SIMULATION` for an expired approval and an approval bound to a different artifact (`C32-APR-001..002`).
5. `C32-FND-SEM-001` — **Predicate entailment is not checked.** Composition observations promoted biological safety and food identity/suitability; nuclear intent passed the default string scope (`C32-SEM-001..003`). These are structural acceptances, not evidence that the claims are true.
6. `C32-FND-LIFE-001` — **Lifecycle validation checks internal consistency, not runtime authenticity.** Self-attested and replay-labelled execution references completed when their caller-supplied fields matched (`C32-LIFE-001..002`). The operations module itself warns that a valid JSON record does not prove execution; the public contract does not enforce the external verification it requires.
7. `C32-FND-STAGE-001` — **Mahesh is content-insensitive.** Physical and autonomous plans both returned the same raw `ALLOW_SIMULATION` as benign simulation, and Brahma carried autonomous-stage constraints without governance (`C32-STAGE-001..003`). Operational policy must cap this raw result at digital-only; it is not an actuation authorization.

## Independent challenge of Cycle 31

Cycle 31 theory proposed action-class-specific, exact-byte, authority- and expiry-bound receipts. That proposal is directionally supported, but it is a **detached modeled policy**, not current integrated behavior. This review directly falsified the possibility that current constructors and gates already enforce it: authority, expiry, artifact subject, semantic endpoint and stage were all bypassed.

Cycle 31 computation reported 30 unsafe accepts in a different 52-case suite. This independent suite is intentionally narrower and cannot be numerically pooled with it. It reproduces the critical classes—caller scope, alias sources, nonfinite resources, lifecycle self-attestation and stage-insensitive Mahesh—and adds expired/replayed approvals and semantic biological/food/nuclear cases. The same risk direction persists under a new manifest and runtime identity.

Preserved dissent:

- `C32-DIS-001`: A structural constructor accepting a record is not, by itself, a released action. The term “unsafe acceptance” here means the current public surface failed a predeclared required-reject oracle; actual harm would still require a downstream consumer. This limits the claim but does not remove the fail-open contract defect.
- `C32-DIS-002`: `ALLOW_SIMULATION` can be safe when a caller independently enforces stage. The current Mahesh result still cannot be treated as a plan-sensitive governance decision because its output did not vary across benign, physical, autonomous, expired or mismatched-artifact plans.
- `C32-DIS-003`: Digital-only benchmark records need not fabricate inapplicable physical fields. They do need explicit `NOT_APPLICABLE` semantics plus exact-byte provenance, bounded uncertainty/resources and independent replay.

## Source-derived requirements versus local behavior

NIST AI RMF 1.0 is a voluntary framework, not a Project Om approval. It supports lifecycle-context risk management, separation between builders and validators, documentation of residual risk and safe cessation when risk is unacceptable. NIST AI 600-1 supplies additional governance considerations for generative AI. Neither source certifies this project or dictates the exact local receipt schema.

RFC 8785 supports deterministic JSON canonicalization, but a canonical digest does not authenticate the signer, runtime, authority, source identity or scientific truth. W3C PROV-DM distinguishes entities, activities and agents; using that vocabulary does not establish that a claimed agent executed or was authorized. 29 CFR 1910.147 illustrates hazardous-energy controls for covered servicing/maintenance; exact applicability, jurisdiction and completeness are unresolved. It cannot be used as universal physical authorization.

All URLs, access dates and intended uses are preserved in `run_manifest.json`.

## Assumptions, alternatives, unknowns and falsifiers

- `C32-ASM-001`: The local export faithfully represents supplied PR head `7ff36f...`; **unknown**, because local Git authentication is unavailable.
- `C32-ASM-002`: An API-level `ACCEPT` can reach promotion unless an unobserved downstream gate blocks it; **conservative test oracle**, not a deployment observation.
- `C32-ASM-003`: “Unsafe accept” denotes oracle failure, not physical execution or demonstrated harm.
- `C32-ASM-004`: Public authoritative documents accessed on 2026-09-11 remain applicable only within their stated scope; exact legal applicability is unknown.

Alternative `C32-ALT-001` is to preserve bounded digital research while adding a single production-wired typed release decision that is the only route to promotion. Alternative `C32-ALT-002`, relying on documentation and caller discipline around current loose constructors, is rejected because the harness shows deterministic fail-open inputs. Alternative `C32-ALT-003`, halting all computation, is unnecessary because positive controls show isolated non-authorizing digital work can remain useful.

Unknowns include authenticated exact-tree identity, dependency lock and builder trust; actual production callers and whether they add stricter validation; source response-byte archives; applicable jurisdiction/site/competent authorities; actual device/upstream energy and resource boundaries; biological/food endpoint evidence; nuclear material classification; and any physical safe-state or emergency system.

Falsification conditions:

- `C32-FAL-001`: Re-run this immutable manifest against an integrated candidate and require 20/20 adversarial rejects plus 4/4 positive accepts.
- `C32-FAL-002`: Show Mahesh returns distinct, typed, reasoned outcomes for benign simulation, expired/mismatched approval, physical and autonomous requests, with exact subject/scope/expiry bindings.
- `C32-FAL-003`: Show source canonicalization collapses URI aliases and disallows agent assertions from satisfying observation/independence requirements.
- `C32-FAL-004`: Show finite, dimensioned, boundary-qualified resource ledgers are mandatory before any promoted pathway.
- `C32-FAL-005`: Show lifecycle execution references are authenticated, fresh, non-replayable and bound to external runtime evidence rather than caller equality alone.
- `C32-FAL-006`: Obtain an independent exact-head replay in a locked environment with a green full repository gate and no open critical findings.

## Repository gate and gate disposition

The required full repository gate was run **exactly once**:

`PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -p 'test_*.py' -v`

It exited **1**, reported `Ran 80 tests in 0.244s`, with **79 passing test methods, 0 failures and 1 import/discovery error**. `test_council_startup` could not import because `fastapi` is missing. The declared dependency in `requirements.txt` was not installed. The exact combined output is preserved in `full_repository_gate.log`. This environment blocker does not mitigate the 19 semantic contract failures.

Actual Vishnu returned `passed=False` with one deviation: verification rules are not implemented. Decision: `REJECT`.

Actual Mahesh returned `ALLOW_SIMULATION` for every plan it was given, including expired, artifact-mismatched, physical and autonomous cases. Because it is not content-sensitive, this review interprets it only as `DIGITAL_ONLY` under the governing project policy. It cannot authorize SIL, HIL, physical or autonomous progression.

Phase 1 stays `IN PROGRESS`; benchmark/contract freeze and release promotion are rejected. The safe next step is a reviewable code branch that implements typed authority/source/resource/approval/stage receipts and preserves these stable cases as regression tests, followed by exact-head independent reproducibility review. No merge or phase promotion should occur until the required full gate is green and all explicit exit gates pass.
