# Cycle147 Brahma contract-v14 recovery

Verdict: **PASS_BOUNDED_PR75_CONTRACT_V14_CANDIDATE_PENDING_INDEPENDENT_REVIEW**.

The exact frozen PR #75 head `0ecaaa3ea7645ffc215b1159da90a59cf8279d3b` was authenticated as open, draft and unmerged. Cycle146 Safety's 23-case rejection was reproduced twice before remediation: 15 unexpected accepts and seven premature callbacks per run, with zero false rejects and zero untyped errors.

Contract-v14 now requires exact built-in `str` and `bytes` before caller-controlled special methods, rejects lone surrogates and all Unicode noncharacters before blob hashing, and treats `COM\u00b9`-`COM\u00b3` and `LPT\u00b9`-`LPT\u00b3` as reserved portable-device aliases. All fresh23 cases pass twice with zero unexpected accepts, false rejects, untyped errors or premature callbacks.

Retained replays pass twice: historical 54/54 invalid with 6/6 controls, implementation 15/15 with 6/6 controls, and independent fixture replay 52/52 with 5/5 controls. Repository gates pass twice: focused 31/31, affected 88/88, startup 3/3, full 272/272 and compileall with zero errors. The analytical safe-water replay is byte-identical at 7,424 bytes and SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6` in both runs.

This is a bounded software candidate, not independent scientific acceptance or physical capability. Phase 1 remains `IN_PROGRESS`; external bodies remain `0/4`; Vishnu remains `REJECTED`; Mahesh remains `DIGITAL_ONLY`; promotions remain `0`. No external authority, merge, deployment or physical execution occurred. Fresh exact-head Safety and Metrology reviews remain required.
