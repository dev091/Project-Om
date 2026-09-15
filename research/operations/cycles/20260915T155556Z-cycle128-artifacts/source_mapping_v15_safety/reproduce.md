# Reproduce Cycle 128 PR 57 independent Safety review

Use Python 3.12.14 with Unicode database 15.0.0. Create two separate transient copies of the exact PR 57 tree. Use environment A with `PYTHONHASHSEED=0 TZ=UTC LC_ALL=C.UTF-8` and environment B with `PYTHONHASHSEED=733 TZ=Pacific/Kiritimati LC_ALL=C.UTF-8`.

Run the commands in `commands.log`. Authentication must match all 26 manifest entries, the 6,786-byte stored canonical preimage, and root `a9dc43219e3d1fb6225adabde463c0e854dc5481a099fcb1edce4003f5e5586b`.

For the v14 counterexample, use exact v14 implementation blob `f4ba8add4bee1bb93be89bc21231ef246f1ab23a` and exact Cycle127 Safety runner blob `269c151561d86d8ad08f30dc79602b683f8ae559`. Copy the archived runner to the transient repository root before invocation because it resolves the v14 target from its own parent. Exit 1 is expected with 28 unsafe accepts and six prevalidation callbacks.

For v15, expect focused 47/47, boundary 192/192, retained Safety 339/339, repository 126/126, retained mapping 3,328 component executions / 4,014 observed assertions, and fresh 379/379. The fresh matrix enumerates the full Unicode category Cf set for Unicode 15.0.0 (170 scalars), raw and Windows path aliases, exact and hostile keys, wrong values, resource boundaries, callback order, and valid NFC Unicode.

All paired receipts must be byte-identical. Any identity mismatch, untyped exception, unsafe accept, false reject, unexpected callback/hash/equality call, FD delta, classification drift, outcome drift, or output drift changes the verdict to REJECT.

