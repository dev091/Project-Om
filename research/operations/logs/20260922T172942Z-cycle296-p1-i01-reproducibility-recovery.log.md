# Cycle 296 P1-I01 reproducibility recovery — execution log

## Provenance and ownership

- Actual specialist runtime: `/root/cycle296_reproducibility_recovery`
- Logical identity: `software_engineering::reliability_engineer`
- Start evidence: fresh reconstruction directory birth `2026-09-22T17:11:58.416759908Z`
- Exact input main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`, tree `c5dfc94d4eff8e145ec966430955600da6da55ee`
- Exact rejected input: PR #241 `1adb7518cd963da0e93ea95528848370144257a1`, tree `3654344a7ed0dbaa0bd4051edd82a647e562762a`
- Independent P1-M01 rejection: operations `96f0e530a4f03d248d958dfb663bc3409820a23e`, review blob `9143499db52914f75f537458093f4872695de637`
- Prior operations head at ownership check: `58e162fedeb2bc54e963668766d79f3bc47ebc0c`; compare to branch returned `identical`, ahead/behind `0/0`; no stale Cycle 296 source owner or running record found.

PR #241 remained open, draft, unmerged and unchanged at the same head. No concurrent source owner was found. Source recovery used the exact seven repository-backed PR #241 blobs, not copied claims.

## Bounded source result

- Fresh branch: `feat/cycle296-reproducibility-bounds-20260922`
- Draft PR: #242
- Commit: `5afd1e7bd3b01603bbc99ccefaa6f2fd617e4cea`
- Tree: `9a5cded500c6f64fcd852d68d86c17a32f5a2e75`
- Parent: exact current main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Scope: nine paths: recovered seven, plus `requirements-cycle296.lock` and `validation/cycle296-environment-lock.json`.

The workflow pins third-party actions to full commits, replaces `ubuntu-latest` with the fixed `ubuntu-24.04` selector, and records the resolved hosted image/OS/Python identity. GitHub workflow syntax does not offer a hosted-runner image digest selector, so the exact runtime image remains observed evidence rather than a source pin. The lock binds CPython 3.12.14, all direct/transitive package versions, lock SHA-256/bytes, and action commits. The trusted finalizer applies a 300-second command ceiling, 262,144-byte per-command output ceiling, 2,097,152-byte aggregate ceiling, process-group termination, atomic evidence writes and explicit `TIMEOUT`, `OUTPUT_LIMIT`, `AGGREGATE_LIMIT` and command-failure states. Exact operational evidence artifacts are mandatory and absence fails closed.

Verified action sources (accessed 2026-09-22):

- `actions/checkout` `11bd71901bbe5b1630ceea73d27597364c9af683`: https://github.com/actions/checkout/commit/11bd71901bbe5b1630ceea73d27597364c9af683
- `actions/setup-python` `42375524e23c412d93fb67b49958b491fce71c38`: https://github.com/actions/setup-python/commit/42375524e23c412d93fb67b49958b491fce71c38
- `actions/upload-artifact` `ea165f8d65b6e75b540449e92b4886f43607fa02`: https://github.com/actions/upload-artifact/commit/ea165f8d65b6e75b540449e92b4886f43607fa02

## Exact local evidence

- Corrected compile command over existing `src scripts tests`: PASS. The earlier broad compile invocation named absent `examples`, emitted `Can't list 'examples'`, and is retained as insufficient despite exit zero; it was not used as acceptance evidence.
- Parsed workflow plus AST/semantic validator: PASS.
- Targeted behavior/mutation suite: `17/17` PASS twice.
- Retained 72 attacks plus 8 metrology regressions: `80/80` expected rejects; false accepts `0`, false rejects `0`.
- Exact-main default/affected discovery: `58/58` PASS in 3.530 s; one non-failing Starlette/httpx deprecation warning.
- Pre/post source manifests: identical; external bytecode cache roots used.
- Exact Git source blobs, SHA-256 and bytes read back after publication: `9/9` matched.

| Path | Git blob | SHA-256 | Bytes |
|---|---|---:|---:|
| `.github/workflows/cycle293-exact-revision-dispatch.yml` | `16a4e1e0ee7d9834d35dc0b20f804abd58e1fea5` | `3229c27aaa2196a6d97aaa2fbccb41eef1bf6675436c92a375579a0de1e8fca2` | 14387 |
| `scripts/cycle293_authority.py` | `7cd8970c98fe7ef48e3904eb782cb6b1a3ebe679` | `7566651204daed67a3959af7a6dccd6500b49ab6fcc6c2c1912a2a6d48ea4ce6` | 21657 |
| `scripts/cycle293_finalize.py` | `cee3cdf08f4600ab0d67e4ed9386f8e135c2c551` | `c42795ac3ac88a664fa54bf18d4bfa622543d3b13a5a663dbecc3b4eeae0eeb0` | 16812 |
| `scripts/validate_cycle293_dispatcher.py` | `c00161d7a44ceca22eaf0625548533565a993f18` | `2ba81d28341685a85a60a89d7c36b9935822b7b360c200c5934fd58dfb39f8e2` | 14621 |
| `tests/test_cycle293_immutable_dispatcher.py` | `068c45295b41115e2427bd35dc87b769dc87cfd8` | `3e7fa6751ca6f308dd80fa7f1b5f57cbdd8f56156251d098e3f3e643cf00051a` | 23458 |
| `validation/cycle293-dispatcher-attack-ledger.json` | `9e2e78e8ea673d44bac00258c230d3e33c50fae1` | `4a7e5806339fe4841b759d9c080d11f6936e423c31fb58a1302726b41109835c` | 931 |
| `validation/cycle293-dispatcher-attack-matrix.json` | `c16937731b82c9277306a7feef9b619a3942f290` | `6c5567852aee67dd48b7e9ae8ae22ddfdcc6e1120f0fbba56a3e5cf830ded545` | 6822 |
| `requirements-cycle296.lock` | `8d31c9ba442afd7ed19033a5715e99a0e63852cc` | `6fb297563d22ca9c183d27cd62406c5434b7350d8e22691b2da14a5ec08394ba` | 385 |
| `validation/cycle296-environment-lock.json` | `45c4fe10c2b042d382f588671bd392cf65dd778d` | `9328318eec3a49cccf7e35d4309911cf279d39a01fb935c77775df3f344d09fd` | 1142 |

## Generic CI inspection

- Run `35760512687`, job `106857091023`: SUCCESS.
- Raw checkout log fetched `pull/242/merge` and checked out synthetic merge `82356663e304f02a9b143914d93489da77501518` (`Merge 5afd1e7... into 9a6265...`), not exact source head.
- Runner observed: `ubuntu-24.04` image `20260907.300.1`, Ubuntu 24.04.5, runner `2.337.0`, CPython 3.12.14.
- Generic workflow still used mutable `actions/checkout@v4` and `actions/setup-python@v5`; those are main's unrelated generic compatibility workflow, not the candidate manual dispatcher.
- Generic CI compile PASS and `58/58` tests PASS in 2.569 s; artifacts `0`.
- Classification: `SYNTHETIC_MERGE_COMPATIBILITY_ONLY`. It is not exact-head execution, exact operational evidence, source authority or acceptance.

## Boundaries, uncertainty and falsification

No dispatch, merge, authority/readiness publication, accepted verdict, permission/credential/billing mutation, deployment, paid API, external message or physical action occurred. Exact operational artifacts remain absent by design; candidate source explicitly fails closed on that absence. Package versions are exactly locked and the lock file is checksummed, but PyPI distribution-file hashes are not claimed. The hosted runner selector is fixed but its resolved image is only runtime-observed because GitHub does not support a hosted image digest in `runs-on` syntax.

Falsify this local-green disposition if any independent review finds a mutation accepted, a missing/oversized operational artifact accepted, a command capable of bypassing the trusted bounded runner, a dependency/environment identity mismatch accepted, a source blob mismatch, or a purported exact run that checks out anything other than frozen head `5afd1e7bd3b01603bbc99ccefaa6f2fd617e4cea` with required artifacts. Phase 1 remains `IN_PROGRESS`; source bodies `UNVERIFIED_0_OF_4`; Vishnu `NOT_GRANTED`; Mahesh `DIGITAL_ONLY`.

Correction provenance: the first operations commit for this log omitted the three characters `8ae` while transcribing the attack-matrix SHA-256. The source blob and repository read-back were correct; this successor operations commit records the full 64-hex digest shown above and retains the erroneous predecessor in Git history.
