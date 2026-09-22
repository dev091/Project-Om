# Cycle 296 P1-M01 independent reproducibility review

- Task: `P1-M01`
- Team / role: `metrology_verification::reproducibility_reviewer`
- Runtime: `/root/cycle296_p1m01_repro_review`
- Run identity: `cycle296-p1m01-metrology-5afd1e7b`
- Draft PR: [#242](https://github.com/dev091/Project-Om/pull/242)
- Exact head/tree: `5afd1e7bd3b01603bbc99ccefaa6f2fd617e4cea` / `9a5cded500c6f64fcd852d68d86c17a32f5a2e75`
- Sole parent main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Verdict: **REJECT**
- Operational state: **NO DISPATCH / NOT ACCEPTED**

## Independence and provenance

This review began only after PR #242 was frozen. It used distinct P1-M01 output paths and did not read or consume the parallel governance review. Repository PR and raw Git objects reconfirmed the draft remained open/unmerged at the exact head, the commit had the stated sole parent, and main remained unchanged.

A clean repository-backed reconstruction produced Git tree `9a5cded500c6f64fcd852d68d86c17a32f5a2e75` in two independent directories. All nine changed paths matched the remote candidate blobs, bytes and SHA-256 identities:

| path | bytes | Git blob | SHA-256 |
|---|---:|---|---|
| `.github/workflows/cycle293-exact-revision-dispatch.yml` | 14387 | `16a4e1e0ee7d9834d35dc0b20f804abd58e1fea5` | `3229c27aaa2196a6d97aaa2fbccb41eef1bf6675436c92a375579a0de1e8fca2` |
| `requirements-cycle296.lock` | 385 | `8d31c9ba442afd7ed19033a5715e99a0e63852cc` | `6fb297563d22ca9c183d27cd62406c5434b7350d8e22691b2da14a5ec08394ba` |
| `scripts/cycle293_authority.py` | 21657 | `7cd8970c98fe7ef48e3904eb782cb6b1a3ebe679` | `7566651204daed67a3959af7a6dccd6500b49ab6fcc6c2c1912a2a6d48ea4ce6` |
| `scripts/cycle293_finalize.py` | 16812 | `cee3cdf08f4600ab0d67e4ed9386f8e135c2c551` | `c42795ac3ac88a664fa54bf18d4bfa622543d3b13a5a663dbecc3b4eeae0eeb0` |
| `scripts/validate_cycle293_dispatcher.py` | 14621 | `c00161d7a44ceca22eaf0625548533565a993f18` | `2ba81d28341685a85a60a89d7c36b9935822b7b360c200c5934fd58dfb39f8e2` |
| `tests/test_cycle293_immutable_dispatcher.py` | 23458 | `068c45295b41115e2427bd35dc87b769dc87cfd8` | `3e7fa6751ca6f308dd80fa7f1b5f57cbdd8f56156251d098e3f3e643cf00051a` |
| `validation/cycle293-dispatcher-attack-ledger.json` | 931 | `9e2e78e8ea673d44bac00258c230d3e33c50fae1` | `4a7e5806339fe4841b759d9c080d11f6936e423c31fb58a1302726b41109835c` |
| `validation/cycle293-dispatcher-attack-matrix.json` | 6822 | `c16937731b82c9277306a7feef9b619a3942f290` | `6c5567852aee67dd48b7e9ae8ae22ddfdcc6e1120f0fbba56a3e5cf830ded545` |
| `validation/cycle296-environment-lock.json` | 1142 | `45c4fe10c2b042d382f588671bd392cf65dd778d` | `9328318eec3a49cccf7e35d4309911cf279d39a01fb935c77775df3f344d09fd` |

## Reproduction results

- CPython: `3.12.14`.
- Compile: PASS.
- YAML/AST semantic validator: PASS.
- Targeted suite initial run: **16/17 PASS, 1 FAIL** because the clean host did not yet contain the candidate's locked dependencies. This negative result is retained.
- Diagnosed, allowed retry after isolated installation from the candidate lock: **17/17 PASS**.
- Second planned replay in a distinct non-overlay directory and external pycache: **17/17 PASS**.
- Full exact-tree discovery: **58/58 PASS**.
- Published matrix ledger: **80 entries / 80 declared REJECT / 0 declared false accepts / 0 declared false rejects**, unique nonblank case names. This is a structural ledger replay, not 80 independent behavior executions; the repository test asserts the committed declarations.
- Independent fail-close controls: output over-limit `rc=125/OUTPUT_LIMIT` with 393216 observed and 262144 retained bytes; timeout `rc=124/TIMEOUT`; aggregate over-limit `rc=126/AGGREGATE_LIMIT`; absent exact-operational contract `rc=1/FAIL_EVIDENCE_CONTRACT` with 27/27 expected artifacts missing.
- Pre/post source tree: identical and clean at `9a5cded500c6f64fcd852d68d86c17a32f5a2e75`.

All three action SHAs resolved in their upstream repositories: checkout 4.2.2 `11bd719...`, setup-python `4237552...`, and upload-artifact `ea165f8...`.

## Rejection findings

### M1 — High: dependency artifacts remain unauthenticated

The lock contains 22 exact `name==version` pins and its 385 bytes are SHA-256-bound by the environment manifest, but it contains **zero package artifact hashes**. The workflow performs `pip install -r requirements-cycle296.lock` against the package index. The environment verifier checks only distribution names and versions; it does not bind wheel/sdist bytes or the installed file closure.

The local reproduction demonstrates why environment materialization matters: before isolated dependency installation, the targeted run failed 1/17; after resolution it passed. Version equality is useful but does not prove the same package bytes were installed.

Falsification: commit a platform-specific hash-locked requirements set (for example `--require-hashes` with every allowed wheel/sdist SHA-256), enforce hash-required installation, and include the resolved artifact/file identities in the checksummed environment evidence.

### M2 — High: runner identity is recorded but not required

The workflow uses the stable selector `ubuntu-24.04`, but `verify_environment` copies `runner_label` from the repository lock rather than observing it. It records `ImageOS` and `ImageVersion` if present but does not require either. An independent negative control explicitly removed both variables; verification still returned **PASS** with `runner_image_os=LOCAL_UNSET`, `runner_image_version=LOCAL_UNSET`, and the claimed `runner_label=ubuntu-24.04`.

Therefore a PASS environment artifact need not contain the runner-image identity promised by the PR contract.

Falsification: fail closed unless the actual runner OS/architecture/image name and version are present, schema-valid and consistent with the permitted runner contract; bind those observed values into final checksums and add missing/spoofed/mismatched identity regressions.

### M3 — Medium: the 80-case matrix is a self-declared ledger, not an executable replay

The ledger is internally consistent, and committed behavior tests cover important authority/finalizer and new limit mutations. However, `test_committed_matrix_is_complete_and_zero_error` proves only that the JSON itself says 80 REJECT outcomes. It does not execute one behavior mutation per matrix entry or derive each `actual` verdict. Only 17 matrix case names are literal in the test source; semantic coverage exists for additional cases but cannot be audited as an exact 80-case run from the artifact.

Falsification: publish an executable one-to-one mutation harness that emits per-case command, target bytes, validator/test return codes and derived verdict for all 80 unique cases, then reproduce 80/80 on the frozen head.

### M4 — Medium: no exact operational artifact exists

The only remote run is generic CI run [35760512687](https://github.com/dev091/Project-Om/actions/runs/35760512687). Raw logs show checkout of two-parent synthetic merge `82356663...`, whose tree equals the candidate tree, followed by **58/58 PASS**. It used the generic workflow's mutable `actions/checkout@v4`, `actions/setup-python@v5`, and `requirements.txt`, and produced **0 artifacts**.

This is useful tree-compatibility evidence, but it does not execute the new dispatcher, trusted staging, bounded command evidence, environment manifest, finalization or upload contract. The local missing-artifact control correctly fails closed; end-to-end execution remains unobserved.

Falsification: after M1-M3 remediation and independent review, publish repository-backed authority/readiness, execute exactly one authorized exact-revision workflow, and inspect raw logs plus downloaded artifact bytes/checksums. Retain any failure.

## Decision and limits

**REJECT exact head `5afd1e7bd3b01603bbc99ccefaa6f2fd617e4cea` for P1-M01 reproducibility acceptance.** The candidate materially improves action references, time/output limits and missing-evidence behavior, but it does not authenticate dependency artifacts, allows absent runner identity to pass, does not provide an executable 80-case result, and has no exact operational artifact.

This verdict applies only to the frozen exact head. It does not relabel PRs #238-#241 or Cycle 42. No dispatch, merge, PR/source mutation, authority publication, permission/credential/billing change, deployment, external message, paid model/API, physical action or other repository occurred.

Uncertainty: GitHub-hosted runner images cannot be pinned by workflow label alone, and no exact dispatcher artifact exists to assess real process-tree termination, evidence budgets or upload behavior. These uncertainties are acceptance blockers, not evidence of failure in scientific claims.

Phase 1 remains `IN_PROGRESS`; source bodies remain `UNVERIFIED_0_OF_4`; Vishnu remains `NOT_GRANTED`; Mahesh remains `DIGITAL_ONLY`.
