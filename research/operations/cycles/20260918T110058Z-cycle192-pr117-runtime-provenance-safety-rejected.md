# Cycle 192 — PR #117 parser recovery passes CI but Safety rejects runtime provenance

- Cycle ID: `20260918T110058Z-cycle192-pr117-runtime-provenance-safety-rejected`
- Operations parent: `b3314100ac4a15be1340a4debb92af52bf360e9e`
- Implementation publication: `2026-09-18T10:47:06Z`
- Independent review window: `2026-09-18T10:51:53Z`–`2026-09-18T11:00:00Z`
- Overall verdict: `REJECT`
- Phase 1: `IN_PROGRESS`

## Preflight and ownership

The lead assistant read the current required plan, Phase 1 status, council configuration, Research Council skill, and operations contract from `main`; read Cycle 191 from `om-research-operations`; read `AGENTS.md` and the workbench skill from the current PR #2 head; and read the integration plan from the current PR #3 head. Exact heads at dispatch were:

- `main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- operations: `b3314100ac4a15be1340a4debb92af52bf360e9e`
- PR #1: `934fc0194b014b65588191f61ec698ffe1d864d0`
- PR #2: `5bdfbc6cf2468b3254c185ee16a8c5a3cd683c1d`
- PR #3: `d2800e79b6cea92058e587e860553d44f3442fcf`
- PR #107: `9cb4dea3985ecfee3a735082e347bd5c6c170f06`
- rejected PR #116: `7591262475f1834a6fa1253ba27fd3a666e412f7`

PRs #1, #2, #3, #107, and #116 had no submitted GitHub reviews. There was no newer PR or competing operations writer. Cycle 191's parser-prebudget, runtime-provenance, and inherited-skip failures remained rejected inputs.

## Actual specialist executions

1. `scientific_computing::computational_scientist`
   - Runtime: `/root/cycle191_parser_lock_impl`
   - Task: `P1-CI-R13`
   - Scope: fresh direct PR #107 successor closing Cycle 191 parser recursion, loaded-runtime identity, and skipped-suite defects.
   - First externally observed publication: `2026-09-18T10:47:06Z`; dedicated runner started `2026-09-18T10:47:13.7957523Z`.
2. `safety_ethics_governance::skeptic_red_team`
   - Runtime: `/root/cycle191_safety_review`
   - Task: `P1-CI-R14`
   - Initial attempt failed at the platform classification boundary and produced no scientific or repository result. The error is retained. One and only one read-only retry ran `2026-09-18T10:51:53Z`–`11:00:00Z`.
   - Verdict: `REJECT_BOUNDED_RUNTIME_PROVENANCE_COLLISION`.
3. `metrology_verification::reproducibility_reviewer`
   - Runtime: `/root/cycle191_metrology_review`
   - Task: `P1-CI-R15`
   - Review window: `2026-09-18T10:52:04Z`–`10:58:28Z`.
   - Verdict: `PASS_BOUNDED_REPRODUCIBILITY`, software-only and `NON_AUTHENTICATING`.

Safety and Metrology reviewed the same immutable head independently and did not share conclusions before returning them. Their disagreement is preserved; Safety's consequential blocker controls the overall decision.

## Frozen candidate

- Draft PR: https://github.com/dev091/Project-Om/pull/117
- branch: `phase1-pr107-sidecar-runtime-bounds-cycle192`
- head: `13bcd21528c43c51bc438bac08d60125183bf8f9`
- tree: `13666fc4a009ee9a2a51fbb449cf26a5db2a4c1e`
- sole parent/base: PR #107 `9cb4dea3985ecfee3a735082e347bd5c6c170f06`
- lineage: one commit ahead, zero behind; `640/640` parent blobs unchanged; exactly three additions.

Added blobs:

- `.github/workflows/pr107-sidecar-ci.yml`: 5,558 bytes, blob `2d189ae682a6722f017698bd67da6f1f828eaa50`
- `tests/test_pr107_sidecar_ci.py`: 25,470 bytes, blob `0303d16e5f2df52fba71a378d88645ac15ea30c6`
- `tools/verify_pr107_sidecar_ci.py`: 43,605 bytes, blob `46cd2be5d863c365e33a36fa7f59ef06b0cbe13e`

No retry was used. A pre-publication local test exposed an incorrect non-GitHub branch expectation; the specialist diagnosed and fixed it before any remote candidate was published. No remote failure was erased or rerun.

## Exact execution evidence

Dedicated run https://github.com/dev091/Project-Om/actions/runs/35336414989, job `105572174082`, completed successfully:

- focused suite: `33/33 ×2`
- both trailers: plain `OK`, no skips or errors
- exact verifier: `PASS_BOUNDED_ADDITIVE_SIDECAR_ONLY ×2`
- artifact `10542978590`: 1,653,840 bytes; API and independent download SHA-256 `7eb984750791083f73bda3aca058704ce4fab82fb9642f35f3ab3807c20ca4a7`
- byte-identical receipt SHA-256: `a8f480a6ce2df9dda952c46e456db8e0af27fab29b51f055b1339933781cc453`
- exact-head tar SHA-256: `3ad7d63a0dae012ca27579fac2f0988c027011d564719210229344ddb908c2ed`

Inherited run https://github.com/dev091/Project-Om/actions/runs/35336414882, job `105572173984`, also completed successfully:

- Unicode: `27/27 ×2`
- full discovery: `717/717 ×2`
- four plain `OK` trailers; zero skips/errors
- artifact `10542722553`: API and independent download SHA-256 `39d94a83b26248ee631b9b6987616f432ce0df8d7ac9b42cebe16842f13011f9`

Historical exact-parent workflows remained red with unchanged reason `BRAHMA_NONAUTHENTICATING_METADATA_MUST_DIRECTLY_PARENT_REJECTED_PR105`:

- run `35336414935`, artifact `10543023581`, SHA-256 `605397e2ed344f959fe40cafc0ef6c8d4893e482d764950f118158ce365ea164`
- run `35336414990`, artifact `10542447887`, SHA-256 `b14cfb7e075fd83337718419665a221906480f5f45db08eb7879bd109add106d`

They were neither rerun nor relabelled.

## Parser and dependency recovery

The candidate retained the exact PyYAML wheel:

- name: `pyyaml-6.0.3-cp312-cp312-manylinux2014_x86_64.manylinux_2_17_x86_64.manylinux_2_28_x86_64.whl`
- bytes: `807,870`
- SHA-256: `ba1cc08a7ccde2d2ec775841541641e4548226580ab850948cbfda66a1befcdc`
- publisher metadata checked `2026-09-18`: https://pypi.org/pypi/PyYAML/6.0.3/json
- secure-install policy reference checked `2026-09-18`: https://pip.pypa.io/en/stable/topics/secure-installs/

The installed 26-file distribution reconciled with the wheel and receipt, aggregate SHA-256 `2664b7a661323908bb8d4273c856dda55854963e8ba56753e579af6b5b7b9399`.

The Cycle 191 1,012-byte, depth-500 flow fixture now rejects before composition with `YAML_FLOW_DEPTH_BUDGET_EXCEEDED` in approximately 0.000037 seconds. Boundary checks passed at depth 64/65, line length 8192/8193, line count 4096/4097, and indentation 128/129. Forced `RecursionError` and `MemoryError` produced deterministic structured `NON_AUTHENTICATING` REJECT receipts. The Cycle 190 level-18 alias DAG rejected within 0.0052 seconds. Cycle 189 escape, delimiter, duplicate-key, anchor/merge, tag, alias-cycle, and multidocument cases rejected fail-closed. No `skipUnless` decorators remain.

## Metrology pass

Metrology independently rehashed both artifacts, reconciled the wheel/distribution, and replayed the full focused suite from two extraction paths under new hash seeds: `33/33` in 0.299 and 0.401 seconds with plain `OK`. Separate provenance processes produced identical canonical receipt SHA-256 `7f8d640aa7831c5b0263fdbfdf785f1d45de919343bebda3db784f3728732b2f`; a fake `PYTHONPATH` YAML module was ignored under isolated Python.

The receipt records:

- CPython 3.12.14 launcher: 17,752 bytes
- `libpython3.12.so.1.0`: 29,841,520 bytes, SHA-256 prefix `1fa3c52b`
- 31 mapped runtime objects / 30 shared objects, aggregate SHA-256 prefix `bbe61ee8`

Metrology's bounded pass explicitly does not attest the Python supply chain or any scientific source.

## Safety rejection

Safety independently replayed 25 parser/resource cases and confirmed the recursion, memory, nesting, alias, expression, duplicate-key, tag, multidocument, strict-OK, cleanup, and no-promotion controls. It nevertheless found a material provenance collision:

- `inspect_loaded_runtime()` inventories the executable and mapped shared objects, but the receipt contains zero imported pure-Python standard-library paths.
- Material verifier dependencies such as `json`, `csv`, `importlib.metadata`, `platform`, `subprocess`, `sysconfig`, `zipfile`, and `pathlib` can change bytes and behavior while leaving the recorded executable/libpython/shared-object aggregate unchanged.
- `check_runtime_provenance_collision(identities, dict(identities))` compares an inventory with its copied self, not an immutable reviewed baseline or independent acquisition.

Therefore different Python installations can produce the same recorded runtime provenance while executing different pure-Python verifier semantics. Green tests do not close this integrity boundary.

## Decision and next ready task

PR #117 is **not integration-accepted and not merge-ready**. Its parser and CI recovery is useful bounded evidence, but Safety's runtime-provenance rejection remains controlling.

Next remediation is a fresh direct PR #107 successor that either:

1. hash-binds the full imported pure-Python runtime closure with canonical roots, file bytes, symlink/deletion/replacement checks and an immutable reviewed inventory; or
2. uses a hash-locked hermetic Python runtime/archive and binds that complete identity.

It must compare against independent immutable evidence rather than a copied mapping and add a benign regression proving that a changed loaded pure-Python module changes provenance or rejects. Then both exact-head CI workflows and fresh independent Safety/Metrology reviews must run again.

Unchanged gates:

- publisher-authenticated source bodies: `0/4`
- Vishnu: `NOT_GRANTED`
- Mahesh: `DIGITAL_ONLY`
- Phase 1: `IN_PROGRESS`

`main`, PR #107, trust-loader behavior, permissions, and scientific/physical authorization remained untouched.
