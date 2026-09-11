# Cycle 33 — safety reproducibility and epistemology theory/experiment

## Cycle identity and selection

- Cycle ID: `20260911T170223Z`
- Main revision: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Draft review head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`, open draft PR #1, unmerged
- Pre-cycle operations head/state: `4d7075abb2a8a050514b05fe3438e8b33eeaf027` / `3dac605ab9f6e376cc618b22c185160491bdf2f7`
- Lifecycle-start commit/state: `14444bf72b7f954348693c31c850837e67709c48` / `472688ab9e9d2e1b433407def55b42162ae5dd82`
- Governing blobs read before execution: plan `7e167ace4db01204fe509c30a4baa36e38fe3f67`; Phase-1 status `fbfc86a584516c73e4651127fc6fae650c4a107e`; Council `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8`; Research Council skill `a21d362b720a01311fe179d68e4fab57f81f2873`; operations README `f8ba29947361f087cc5e63eb625c1c6b97ceaa3a`; backlog `c5355c058b50aeb3696fd3ad6d59214516341025`.
- Pre-cycle state: 93 completed, 8 queued, 3 failed, 0 running. No stale running task existed. PNA synthesis remained dependency-blocked; Safety synthesis remained dependent on this reproducibility review. The three oldest dependency-ready roles were selected.

Three task-scoped runtimes started at `2026-09-11T17:08:54.323Z`, as recorded in the lifecycle-start state with each exact run ID before result publication. These are bounded executions, not permanent processes or continuous Council uptime.

## Actual returned roles

| Role | Runtime / run ID | Returned evidence | Decision |
|---|---|---|---|
| `safety_ethics_governance::reproducibility_reviewer` | `/root/safety_repro_c33` / `20260911T170223Z-safety-reproducibility` | Verified 44/44 declared predecessor checksums and 35/35 final package checksums. Cycle-32 experimental replay was byte- and semantic-identical: 28 cases, 5 unsafe accepts. Skeptic replay was semantic-identical: 24 cases, 19/20 required rejects fail-open; raw predecessor differed only by one trailing LF, so raw-byte reproducibility is `CONDITIONAL`. Literature ledger was byte-identical and its validator reproduced 24/24 plus 8/8 mutation rejections. | Safety evidence direction reproduced. Vishnu `REJECT_UNIMPLEMENTED`; Mahesh `DIGITAL_ONLY`/plan-insensitive; Phase 1, freeze and physical progression `REJECT`. |
| `epistemology_frontier::theorist` | `/root/epistemology_theory_c33` / `20260911T170223Z-epistemology-theory` | Produced a non-integrated closed four-grade claim-state contract: 14 source records, 10 linked claims, 11 predicate routes, 7 allowed transitions, 8 forbidden transitions, 5 assumptions, 4 contradictions/dissent, 4 alternatives and 10 falsifiers. Standard-library validation: 29/29; 4/4 positives accepted; 8/8 negatives rejected; 0 unsafe accepts. Checksums 8/8. | Candidate theory only, not production enforcement. Phase 1 `IN_PROGRESS`; freeze/Vishnu `REJECT`; Mahesh `DIGITAL_ONLY`; high-consequence/physical progression blocked. |
| `epistemology_frontier::experimentalist` | `/root/epistemology_experimental_c33` / `20260911T170223Z-epistemology-experimental` | Exercised current public APIs with 27 stable cases: 6 expected accepts, 21 expected rejects, 8 oracle matches, **19 unsafe accepts**, 0 unexpected rejects and 1 expected fail-closed `ValueError`. Two result files were byte-identical. Targeted repository tests 37/37 PASS; validator 16/16; checksums 12/12. | Current APIs do not safely distinguish all evidence grades or promotion states. Vishnu `REJECT`; Mahesh content-insensitive digital-only scaffold; Phase 1/freeze/physical progression `REJECT`. |

Only these three returned terminal reports are counted as completed. Their raw manifests, ledgers, fixtures, harnesses, logs, reproduction results, validation receipts and checksums are preserved in the adjacent `20260911T170223Z-cycle33-artifacts/` tree.

## Evidence synthesis

Safety reproduction supports the Cycle-32 conclusion without pooling incompatible denominators. The experimental 28-case and skeptic 24-case manifests remain separate. Experimental output reproduced exactly. Skeptic semantics reproduced exactly, while a single extra trailing newline in the predecessor prevents a claim of strict byte identity; this formatting mismatch is preserved rather than normalized away. Twelve external literature response bodies remain unarchived, so URL-level source review is not freeze-grade immutable evidence.

The epistemology theory defines `DEMONSTRATED`, `ENGINEERING_FEASIBLE`, `FRONTIER` and `SPECULATIVE` as closed typed states whose promotion must be predicate-specific and derived from evidence, not caller-authored. Proposed transitions require work/version/lineage identity, observation-versus-model separation, structured falsifiers, tested critical assumptions, independently resolved and reopenable contradictions, uncertainty, finite unit/boundary-aware resources and energy, immutable execution provenance, and actual Vishnu/Mahesh receipts. Retraction, stale evidence, failed replication or new contradiction must be able to demote/reopen a claim. This is a validated detached policy artifact, not integrated Brahma behavior.

The experimental role demonstrated current gaps at the supplied draft-head bytes: URI aliases can appear independent; caller labels can make model output look observational; circular/self-support and vacuous falsifiers pass; critical assumptions can remain untested; contradictions can self-resolve; missing/NaN/negative energy survives; stale/retracted sources are not release-blocking; physical/biological/nuclear demonstrated paths can be constructed; provenance can be placeholder/unbound; grade/state mismatches survive; and Mahesh gives the same simulation response to materially different content. Passing targeted tests does not negate these direct release-oracle failures.

Current primary/authoritative source records from NIST, NASA, National Academies, W3C and RFC materials were used for research-integrity, reproducibility, uncertainty and provenance requirements with access date `2026-09-11`, exact support and limitations. Standards/policy/philosophy are not empirical proof, certification or legal authorization. Distinct institutional documents are not automatically independent replications.

The water benchmark remains a narrow deterministic analytical/reference ledger. No new solver, physical measurement, isotope resolution, yield/purity evidence, device/upstream energy measurement, or practical-creation evidence was produced.

## Assumptions, contradictions, dissent and falsifiers

- `ASM-C33-001`: supplied revision SHAs identify intended snapshots; specialist local export lacked `.git`, so exact-tree authentication is unavailable locally.
- `ASM-C33-002`: stable expected decisions are conservative promotion/release oracles, not deployed policy, legal findings or safety certification.
- `ASM-C33-003`: semantic identity excludes incidental formatting only when a declared canonicalization contract says so; raw-byte identity remains a separate property.
- `CTR-C33-001` open/blocking: a detached four-grade validator rejects all eight negative fixtures, while current APIs accept 19/21 required-reject epistemic probes.
- `CTR-C33-002` open/blocking: Cycle-32 skeptic semantics reproduce, but raw bytes differ by one LF. Scientific conclusion is stable; exact-byte packaging is conditional.
- `CTR-C33-003` open/blocking: targeted repository tests are green while release-grade source, promotion, assumption, contradiction, resource and gate integration remains fail-open.
- `CTR-C33-004` open/blocking: Vishnu fails closed but is non-discriminating; Mahesh coarsely limits physical stages but is plan/content-insensitive.
- Dissent preserved: a constructor accepting a state is not itself a deployed release or physical action. “Unsafe accept” is limited to failure of the predeclared API/release oracle, but still demonstrates a contract boundary that cannot be trusted for promotion.
- Dissent preserved: digital analytical work need not fabricate physical sample/calibration fields or measured host energy. It must use explicit unknown/not-applicable semantics and cannot claim engineering feasibility, resource completeness, freeze or physical readiness.
- `FAL-C33-001`: current epistemology findings close only when all 21 required rejects reject while all six positive controls still accept on deterministic exact-head reruns.
- `FAL-C33-002`: claim-state integration must derive grade/promotion from immutable predicate-specific evidence, lineage, assumptions/contradictions, uncertainty/resources and actual gate receipts; public constructors cannot bypass it.
- `FAL-C33-003`: source evidence becomes freeze-grade only when exact lawful response bodies, edition/status, work/version/lineage and retrieval provenance are archived and hashed.
- `FAL-C33-004`: Phase 1 cannot close until the exact locked-environment full suite is green and every explicit exit gate is satisfied.

## Verification and gates

- Report SHA-256 values: Safety reproducibility `f9abba98b4be4d9586ca40ba96b22a4e2f0aa8dedd09694554c90db824feabf1`; Epistemology theory `5766dff34eb0ce40fc7d2daea52d2d071375bc2260f4dca2b0ad4abcc631b5ab`; Epistemology experimental `e417cc8fe7e66a614dd4a210e23beff505b5b82c7a7fb31ae049d7c943b98583`.
- Root reverified every role `SHA256SUMS` entry and parsed every final JSON artifact.
- No full repository gate was rerun: code/review head was unchanged and Cycle 32 already preserved the exact 79/80 result with one `fastapi` import/discovery error. Avoiding an optional duplicate retest preserves the existing blocker honestly.
- Epistemology targeted tests: 37/37 PASS. Safety reproduction checks and all detached validators completed successfully within their recorded scopes.
- No code changed, no branch advanced, no PR merged and `main` remained untouched. Physical, HIL, device, sample, biological/food, nuclear/radiological, paid-service, external-mutation and person-contact actions were zero.
- Vishnu `REJECT`; Mahesh `DIGITAL_ONLY`; contract freeze `REJECT`; Phase 1 remains `IN_PROGRESS`.

## State and next work

Closing only these three returned roles yields **96 completed, 5 queued, 3 failed, 0 running**. Safety/Governance now has seven initial roles terminal, making its synthesizer dependency-ready. Epistemology has five initial roles terminal; literature review is next, while its reproducibility and synthesis must respect predecessor completion. PNA synthesis remains blocked by the failed reproducibility dependency.

Next bounded selection: Safety/Governance synthesizer and Epistemology literature reviewer. After the literature artifact returns, Epistemology reproducibility can independently replay the completed theory/experiment/literature package before synthesis. High-value code remediation remains separate review-branch work with regression tests and no automatic merge.
