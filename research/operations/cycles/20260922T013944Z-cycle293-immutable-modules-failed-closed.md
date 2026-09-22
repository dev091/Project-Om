# Cycle 293 immutable-module recovery — failed closed

- UTC cycle ID: `20260922T013944Z-cycle293-immutable-modules-failed-closed`
- Runtime: `/root/cycle293_immutable_modules_recovery`
- Actual role: `software_engineering::reliability_engineer`
- Predecessor: Cycle 292 safety `REJECT`, operations revision `38907bde2b9c8a3805f8bdc6c59328752e9c2736`
- Exact main inspected: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Verdict: `FAILED_CLOSED / UNPUBLISHED / NO_REVIEW`

## Ownership and frozen state

Exclusive recovery scope was confirmed before local editing. PRs #238, #239, and #240 were not changed and remain rejected/frozen. No branch, PR, workflow dispatch, authority/readiness publication, merge, branch-protection change, permission change, deployment, paid API, or external message was created.

## Bounded local candidate

A seven-file unpublished local candidate (75,120 bytes total) was built:

| Path | SHA-256 | Bytes |
|---|---|---:|
| `.github/workflows/cycle293-exact-revision-dispatch.yml` | `0c1608b2b05a4fa51c41db8c7a542f5de0f374282d0dd1823e5b52bd6c689f10` | 11,480 |
| `scripts/cycle293_authority.py` | `7566651204daed67a3959af7a6dccd6500b49ab6fcc6c2c1912a2a6d48ea4ce6` | 21,657 |
| `scripts/cycle293_finalize.py` | `fd5edfecaa8fa6857c40742098c992b216e78c3970dbd8ae28f8d70163f4b8ca` | 5,172 |
| `scripts/validate_cycle293_dispatcher.py` | `5e36d0baf2f9822749852b16e1f64482704e34f1b4d495010389ea1b6ba0d447` | 10,684 |
| `tests/test_cycle293_immutable_dispatcher.py` | `d873b38336eeebde180278917c04770cbdc30d7821d2dcb771ee08a458cdc2f8` | 19,055 |
| `validation/cycle293-dispatcher-attack-ledger.json` | `c6e700153634d8bb9d47b9e42d9413cef1a6bc5b76f91ca6f08716a4209344fe` | 863 |
| `validation/cycle293-dispatcher-attack-matrix.json` | `d18c069e60236fe184ad0c309dbe1e029acbe6417af35d5328245d68563f8094` | 6,209 |

Design: before candidate checkout, repository/operations-authenticated authority, finalizer, and validator bytes are copied with exclusive creation into a fresh read-only stage; path/blob/SHA-256/size are checked before and after staging. All later invocations use absolute staged paths. Candidate closure binds the workflow and all three reviewed module identities and rejects omission, substitution, relabeling, unsafe paths, non-exact primitive types, and unverified source-body status changes. Credential checks run immediately before candidate commands. Finalization uses a fixed runner-temp root, atomic replacement, complete checksums, and a failure verdict before nonzero exit.

## Executed evidence

- Python compile: PASS.
- Parsed-YAML + AST validator: PASS.
- Targeted behavior/mutation unit suite: `14/14` PASS.
- Named matrix committed locally: `72/72` expected rejections, `0` false accepts, `0` false rejects (68 retained Cycle 292 names plus 4 checkout-boundary regressions).
- First reconstructed integration run exposed inherited checkout cache topology contamination.
- One bounded retry used external `PYTHONPYCACHEPREFIX`; it did not produce a completion summary within the 240-second bound and was terminated by the bound. It is not green evidence and is retained as an incomplete control.
- No exact-current-main full-suite result and no remote source-blob readback exist because nothing was published.

## Blocker and next ready task

Publication acceptance required all source gates green. The exact-current-main default/affected suite was not completed on an exact checkout, so this candidate was not published and no independent review was started. A successor should reconstruct the exact main tree `9a6265a503dcaf2e56298927355859e9e8aa6b9c` in a clean checkout, re-run the bounded default/affected gate plus the behavior/mutation suite, and only then publish a fresh immutable head for independent safety and reproducibility review.

Operational blockers remain unchanged: dispatcher authority is absent, branch-protection read is `403`, and the dispatcher workflow is unmerged. Source bodies remain `UNVERIFIED_0_OF_4`; Vishnu `NOT_GRANTED`; Mahesh `DIGITAL_ONLY`; Phase 1 `IN_PROGRESS`.
