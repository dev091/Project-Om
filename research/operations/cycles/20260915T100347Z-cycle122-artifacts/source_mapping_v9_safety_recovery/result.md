# Cycle 122 PR #51 Safety recovery verdict

Verdict: `REJECT_BOUNDED_EXACT_HEAD_ACCOUNTING_CONFORMANCE`.

The exact immutable draft PR #51 head `847662b2566b86ebc450f1748d8f63a6ce75743c` and tree `00d67c431d41a8c8245d92be4725fe38127459f5` were authenticated. The candidate manifest blob is exactly `8cf68e1670d075932f5020412425730366df1059`; all 76/76 identities reproduce its 19,940-byte preimage and SHA-256 root `71faf2c26a06e58e9b29b064e0299bfe1cacd154f28f7617d939e2554f8269f6`. Authentication before and after execution was identical.

On the supported Python 3.12.14 interpreter, both isolated candidate replays exited zero and reproduced `2714 + 19*2 + 260*2 + (65-63)*2 = 3276`, the 3,958 candidate assertion accounting, and identical receipt SHA-256 `0558d5807062c702acadca86cfdbc2b22138ee65f3f1099bb923c77281e3c521`.

The fresh independent suite ran 146 cases twice. Per run, 133 matched, five malformed/resource cases were unexpectedly accepted, eight exact-type cases escaped as untyped `RuntimeError`, and false rejects, wrong-type hash calls, FD delta, outcome drift and classification drift were all zero. Receipts were byte-identical with SHA-256 `7464843c9dfd593da19a5cf88c9d070954c14aced2a574476db037515cd292b2`.

Findings:

- `C122-SAF-REC-001` HIGH: mutating the public expected-component dict with compensating count changes makes the changed dict its own authority; both alias and copy submissions were accepted as 3276.
- `C122-SAF-REC-002` MEDIUM: `assert_expected_total` performs whole-dict equality before exact type validation; equality-raising values in all eight component positions produced untyped exceptions.
- `C122-SAF-REC-003` MEDIUM: the direct calculator accepted 4,096-, 65,536-, and 1,000,000-bit component integers without a typed resource bound.

The original independent Safety runtime remains `FAILED_PLATFORM_FILTERED_NO_EXECUTION` with 0 tests and 0 findings. A recovery setup attempt using `/usr/bin/python3` is preserved separately; missing dependencies prevented a complete candidate replay, and a local harness keyword defect produced four self-errors. Neither is counted as target behavior. No further recovery is requested.

This is repository conformance evidence only. No source body, acquisition, publication, promotion, merge, deployment, or capability claim occurred; Phase 1 remains `IN_PROGRESS`.
