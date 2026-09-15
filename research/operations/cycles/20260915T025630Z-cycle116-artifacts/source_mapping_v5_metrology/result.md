# Cycle 116 independent mapping v5 Metrology review

Verdict: `REJECT_PAYLOAD_ROOT_MISMATCH_AND_HOST_PATH_CONTAMINATION`.

The frozen PR #45 head `5be0fe515b4ef2a7be862602d7d3b5ff4685a28e` and manifest blob `d63326dbbdd7166a554cadab5373e8bbe321b90c` were authenticated independently. GitHub exact-ref checks bound all 29 declared payload paths to their declared Git blobs, all 34 executable source/test paths used in the replay, and all three repository authority records. The local sparse execution snapshot matched byte count, SHA-256 and Git blob SHA-1 for 29/29 payloads.

All supplied behavior evidence reproduced: 1,908/1,908 executions passed, including focused 104/104 x2, retained 17/17 x2, frozen 217/217 x2, frozen 295/295 x2, frozen 252/252 x2, pre-hash 18/18 and repository 60/60 x2 on the supported dependency environment. Unsafe accepts, false rejects, untyped errors, classification drift and FD delta were zero. A 1,000-iteration positive probe kept file descriptors at 4 and added 128 KiB maximum RSS in 0.320805 seconds. The default environment's missing-`fastapi` failure was reproduced and retained.

`C116-MET-001` (CRITICAL): the package's central root claim is false. An independent implementation serialized the exact 29 published rows according to the documented `path NUL git_blob NUL bytes NUL sha256 LF` algorithm. Both shuffled runs produced 6,065 bytes and root `d876999899c5ec82207439c315e3ebec885f4b4a234a93bf0131b36012b3d83c`, not declared `76c277aef41e85150c5830c42de9fac1e62be30d268b9bc0f2295a0fb92adaec`. This corrects the Cycle 115 statement that the 29-payload root was exact; the previous evidence remains preserved and is not relabeled.

`C116-MET-002` (MEDIUM): two root-covered repository-gate receipts bind an absolute `/workspace/.../.venv-exact/bin/python` path without a declared environment-field exclusion. Canonical behavioral results were stable across hash seed, locale, timezone, ordering and invocation path changes, but rerun receipt bytes are not host-neutral.

Required remediation is a manifest-last corrected root over unchanged authenticated rows, plus canonical host-independent repository-gate receipts or a reviewed exclusion policy. This review does not authenticate or publish any source body. Mapping/authenticated bodies remain 0/4, raw publication and promotions remain zero, and Phase 1 stays `IN_PROGRESS`.
