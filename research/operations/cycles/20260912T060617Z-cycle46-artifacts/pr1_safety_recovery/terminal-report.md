# Cycle 46 — PR #1 manifest-v2 Safety schema review recovery

## Result

`completed` for the bounded independent read-only review task. Exact PR #1
revision `934fc0194b014b65588191f61ec698ffe1d864d0` (tree
`43e679a004c91db861c7072438c6e3d86ceee677`) passes the required schema,
identity, byte-binding, caller-promotion, and scientific-boundary checks. This
is a software/schema review, not a security certification, scientific
demonstration, or physical-execution approval.

Review disposition: **PASS_WITH_BOUNDED_METADATA_DISSENT**. The prior Cycle 45
Safety task remains failed; this is a fresh recovery runtime and conclusion.

## Authentication

- Remote commit `934fc0194b014b65588191f61ec698ffe1d864d0` resolves to tree
  `43e679a004c91db861c7072438c6e3d86ceee677` and parent
  `8d99f1dbeea805234e55cead1e66442d73bac401`.
- Every tracked file in the exact remote tree was recomputed locally: **75/75
  Git blobs matched**, zero missing and zero mismatches.
- Cycle 45 implementation evidence was authenticated at operations checkpoint
  `7fc5a0068405d7735ae17a61941a8385e4d52c89`: terminal blob
  `2febfbd791d7808dd7be3b3c79d1ac24065eda09`, run-manifest blob
  `9525b0f018bee6c0cafd6037e8d31bddacd3b013`, and replay-script blob
  `59dc6390d0a75841cd20c73e3f28798530a27c0f` all matched local bytes.
- Associated GitHub Actions run `34674722081`, job `103502402299`, is completed
  successfully at the exact target head with **99/99 PASS**.

## Verification actually executed

- Independent benign schema/provenance matrix: **24/24 expected**; 20 required
  rejections, four bounded/informational accepts, zero unsafe accepts and zero
  false rejects.
- Stored Cycle 40 matrix: **55/55 expected**; 52 rejects, three bounded accepts,
  zero unsafe accepts and zero false rejects.
- Cycle 44 matrix replayed against the authenticated current tree: **23/23
  expected**; 19 rejects, four bounded accepts, zero unsafe accepts and zero
  false rejects. Its embedded `exact_head` is historical script metadata; the
  current execution target is established independently by the 75/75 tree
  authentication above.
- Combined behavior evidence: **102/102 expected**; 91 rejects, 11 bounded or
  informational accepts, zero unsafe accepts and zero false rejects.
- `python -m unittest tests.test_pna_contract -v`: **17/17 PASS**.
- `python -m unittest discover -s tests -p 'test_*.py' -v`: **99/99 PASS**.
- Exact safe-water golden invariant test passed. The bounded positive report
  remains `FRONTIER`; isotope identity is `UNRESOLVED`, nuclide balance is
  `NOT_EVALUATED`, and `physical_execution=false`.

## Findings

- `CLM:PNA:C46:SCHEMA:001` — manifest v2 rejects v1/legacy
  `authority.code_revision`, unknown or missing fields, and an unbound
  `source_review_revision`. Grade: demonstrated by direct code execution for
  this exact software revision only.
- `CLM:PNA:C46:BINDING:002` — changed manifest bytes, source bytes, source ID,
  canonical revision/path URL, artifact bytes, artifact path, artifact revision,
  and caller-declared digest fail closed. Grade: demonstrated by offline unit
  inputs for this exact revision only.
- `CLM:PNA:C46:PROMOTION:003` — caller flags, explicitly unavailable source
  bodies, and caller-requested evidence promotion do not produce authenticated
  provenance. Grade: demonstrated by direct execution for this exact revision.
- `ASM:PNA:C46:001` — the 75/75 blob comparison is the execution checkout
  identity boundary; untracked review artifacts are outside the target tree.
- `ASM:PNA:C46:002` — temporary digest replacement in candidate-schema cases
  isolates decoder semantics and does not represent authentication of changed
  current bytes.
- `CON:PNA:C46:001` — a repository evidence-bundle byte match authenticates the
  bundle, not the unavailable external response bodies it describes. The source
  bodies remain explicitly unverified.
- `DIS:PNA:C46:001` — auxiliary fields under `authority`
  (`operations_artifact_revision` and failed-candidate identifiers) are only
  format-checked, not relationally bound by `_decode_manifest`. Current-byte
  tampering still fails the compiled digest and these fields cannot issue
  runtime provenance, so this is bounded metadata dissent rather than a
  reproduced promotion bypass. Before final contract freeze, either bind their
  relations or label/move them as informational provenance.

## Falsification conditions and gates

- `FAL:PNA:C46:001`: invalidate the review if the exact target tree differs from
  the authenticated 75-blob inventory.
- `FAL:PNA:C46:002`: invalidate if any legacy/unknown/unbound schema case,
  changed source/path/blob identity, unavailable body, or caller promotion can
  yield authenticated provenance.
- `FAL:PNA:C46:003`: invalidate if stored 55-case, Cycle 44 23-case, water
  golden, affected tests, full tests, or exact-head CI regress.
- `FAL:PNA:C46:004`: metadata dissent becomes blocking if an auxiliary authority
  mutation can affect a provenance receipt or is represented as executing-code
  authentication.

Bounded Safety schema review: `PASS_WITH_DISSENT`. Vishnu/freeze remains
`REJECT` pending independent Metrology replay and every remaining Phase 1 exit
gate. Mahesh remains `DIGITAL_ONLY`; no physical progression is authorized.
External source bodies, isotope/sample identity, minimum/upstream energy,
equipment, yield, purity, kinetics, and emissions remain unknown or unverified.

## Runtime and artifacts

- Task: `phase1-contract-semantics-review-recovery-1/safety_ethics_governance::skeptic_red_team`
- Run: `20260912T061033Z-pr1-semantics-safety-recovery`
- Runtime: `/root/c46_pr1_safety_recovery`
- Started: `2026-09-12T06:10:33.443Z`
- Finished: `2026-09-12T06:15:20.578Z`
- `schema_conformance_review.py`: SHA-256
  `bc8f856630e6afd06baedce026b80fd9af82931607b1e37975b56cc66da11890`
- `schema-conformance-results.json`: SHA-256
  `553e9e49a5134bee0be419edb5f75a4a633aa8aceb02a4e2c64f0983f7f4be87`

Python processes executed the inspected deterministic checks; they are not
independent agents. No repository source, test, branch, PR, operations state,
deployment, permission, credential, billing setting, or physical system was
modified by this specialist.
