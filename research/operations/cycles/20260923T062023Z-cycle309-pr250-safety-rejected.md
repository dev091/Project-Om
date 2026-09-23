# Cycle 309 PR #250 independent Safety checkpoint

- Window: `2026-09-23T06:04:26Z`–`2026-09-23T06:20:23Z`
- Lifecycle: `COMPLETED_REJECTED / NOT_ACCEPTED / NOT_OPERATIONALLY_VERIFIED`
- Task: `P1-S01/P1-I01`
- Actual specialist: `safety_ethics_governance::skeptic_red_team`
- Runtime ID: `/root/cycle309_pr250_safety_replay`
- Frozen PR head/tree: `bf33ee2fb967b14588cd744d5af9083436561c02` / `f30dd4795f9a554266c95041529a64eb6fc9f716`
- Base main: `2d6fa10ef9f01f1de829e073a5f9ab517f0fd4a6`
- Prior operations head at start: `4172575793f237bd0e706340201310da383c4d2a`

Authenticated Git Data API bytes reconstructed a non-truncated 74-blob tree;
local `git write-tree` reproduced the exact remote tree identity. The locked
environment installed `22/22` artifacts. Baseline validator passed, and the
exact-tree full discovery passed `44/44` after one diagnosed environment retry.

Independent direct-text attack replay executed nine cases: one positive
control, six Cycle 306 regressions and two new residuals. Five attacks remained
false accepts and there were zero false rejects. The validator still accepted:

1. a skipped full suite (`if: false`);
2. `continue-on-error: true` on the full suite;
3. credential environment on the setup-python uses step;
4. credential environment on the evidence-upload uses step;
5. verifier checkout with `persist-credentials: true`.

The exact tree contains only `2/16` canonical command modules. All four
canonical command groups exited `1` with missing-module errors. Generic CI run
`35821773793` contains one `core-tests` job and zero artifacts; it is not an
exact three-job operational evidence chain.

Verdict: **REJECT / NOT_ACCEPTED / NOT_OPERATIONALLY_VERIFIED**. No source,
PR, workflow, merge, authority, permission or external-message mutation was
made. This checkpoint and its review evidence are the only operations append.

Next remediation: fresh successor must reject all eight attacks, provide the
repository-backed canonical modules `16/16`, pass all four command groups, and
then produce one inspected exact three-job artifact chain. Independent review
must target that new immutable head.

Phase 1 remains `IN_PROGRESS`; source bodies remain `0/4`, Vishnu remains
`NOT_GRANTED`, and Mahesh remains `DIGITAL_ONLY`.
