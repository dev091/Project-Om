# Cycle 297 checkpoint — P1-S01 safety rejected

Status: **REJECTED / FAIL-CLOSED / NOT ACCEPTED / NOT REVIEW-READY**.

- Frozen [draft PR #243](https://github.com/dev091/Project-Om/pull/243): head `188c7e3a836a2afb0d98a15adbc06b3090fba28d`, tree `1f5097356916e37d380e90327dad0c598c2ca991`, sole parent/main `9a6265a503dcaf2e56298927355859e9e8aa6b9c`.
- Actual independent specialist: `safety_ethics_governance::skeptic_red_team`, runtime `/root/cycle297_p1s01_review`.
- Exact source provenance: 10/10 changed path/blob/SHA-256/byte identities matched.
- Committed replay: validator and compile PASS; focused 19/19; executable matrix 80/80 with 0 false accepts, 0 false rejects, 0 unexecuted; full suite 60/60.
- Independent matrix: 14 cases, **3 false accepts**, 0 false rejects.
- False accepts:
  1. required-label commands replaced by no-ops;
  2. candidate revision/tree/operations/readiness proofs replaced by self-consistent stale values;
  3. dispatcher revision/tree/module identities replaced by a structurally consistent forged proof set.
- Exact operational run/artifact: 0/0. Generic CI run `35768384741` is synthetic-merge evidence and does not satisfy the contract.
- Safety conclusion: the finalizer cross-checks internal structure but does not bind canonical command semantics or reauthenticate final proof values against immutable repository objects. A PASS can therefore be manufactured without proving the required commands or repository identities.

Persisted evidence:

- [start](https://github.com/dev091/Project-Om/blob/aa78bd9a23cd8a49f0ee2b7f314b84fb7392dab7/research/operations/starts/20260922T185343Z-cycle297-p1s01-safety-start.md)
- [execution log](https://github.com/dev091/Project-Om/blob/91757fadcfcfce68da9109f7ab79a9a3dcab15fd/research/operations/logs/20260922T185343Z-cycle297-p1s01-safety.log.md)
- [independent review](https://github.com/dev091/Project-Om/blob/9872dab11064c52655fa7b720d7b04997bbc16dd/research/operations/reviews/cycle297-p1s01-safety-188c7e3a/review.md)
- [structured result](https://github.com/dev091/Project-Om/blob/4b5a4521ebc4b9261a5fba72dc551833182159eb/research/operations/results/20260922T185343Z-cycle297-p1s01-safety-result.json)

Next ready task: publish a fresh successor that binds each required label to canonical authorized argv/command-spec identity and reauthenticates final candidate, operations, dispatcher and module proof bytes against immutable repository objects. Re-run the three exact false-accept regressions before any operational dispatch.

No dispatch/retry/merge/PR mutation/authority/readiness publication/permission or credential change/deployment occurred. Phase 1 remains `IN_PROGRESS`; source bodies `UNVERIFIED_0_OF_4`; Vishnu `NOT_GRANTED`; Mahesh `DIGITAL_ONLY`.
