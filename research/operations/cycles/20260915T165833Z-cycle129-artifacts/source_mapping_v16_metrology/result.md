# Source mapping v16 independent metrology review

Verdict: **REJECT**.

The frozen target authenticates exactly as PR #58 branch `phase1/source-body-shared-key-mapping-v16-cycle129`, head `434a79fc8dd444bcf626e181af4bc95425734060`, tree `a652d0cdab6a171273b33a6585f36c70dc8e6671`, parent `efd220732054c810af16ee7487d704a4b6335210`. The manifest blob is `8537559259fe1451514d6117d30c537ddfcfb2f5`; its declared result blob is `e093c41da27a9873fb82916c41b4bbeeedab18bd`.

Independent byte-level reconstruction matches all 26 declared payload tuples (path, byte length, Git blob SHA-1, SHA-256), with zero mismatches. UTF-8 path-byte sorting and compact lexical-key JSON plus LF produce an exact 6,818-byte preimage and SHA-256 root `c60ce347f5dee2a04a62c632f02d40d8bc95b23f4ba48e6a432bd5ac157428ef`.

The accounting values are also exact. Each bound repository-gate log parses one successful `Ran 126 tests` line and matches its receipt's command, run ID, path, byte length, SHA-256, Git blob SHA-1, candidate head/tree, declared count, passed count, and exit code. The two counts agree. From the authenticated Cycle128 receipt: historical gate 63, stale current gate 71, repetitions 2, stale totals 3,328 executions / 4,014 assertions. Therefore base executions = `3328 - (71-63)*2 = 3312`; base assertions = `4014 - 71*2 = 3872`; corrected executions = `3312 + (126-63)*2 = 3438`; corrected assertions = `3872 + 126*2 = 4124`.

Rejection is required because the sealed focused logs and `reproduce.md` claim success for `tests.test_count_provenance_v12` through `v15`, but those four modules do not exist in execution-source tree `6cb7a9efed0f63046c3c2c54588d635ea498d204`. The exact supplied command failed identically in both environments with four `ModuleNotFoundError`s (21 tests reached, exit 1), contradicting both sealed 64/64 logs. The apparent intended command substitutes `tests.test_evidence_root_v12` through `v15`; that corrected command passed 64/64 twice, but it is not the command recorded in the sealed evidence.

Fresh tests independently found three additional stable defects. A self-consistent receipt/log containing `NOT OK` is accepted because the parser checks only for the `OK\n` substring. A scalar malformed gate-pair element escapes as untyped `TypeError`, and a three-item gate-pair escapes as untyped `ValueError`, contradicting the typed-failure boundary. Both environments reproduced 6/9 fresh tests, with one unsafe acceptance and two untyped errors.

Two independent copies used `PYTHONHASHSEED=17 TZ=UTC LC_ALL=C.UTF-8` and `PYTHONHASHSEED=991 TZ=Pacific/Chatham LC_ALL=C.UTF-8`, with reverse command and receipt order. In each: v16 17/17, full repository 143/143, corrected focused 64/64, Cycle127 192/192 with all failure counters zero, retained Safety339 339/339 with all failure counters zero, compileall exit 0, and exact accounting exit 0. Output receipt hashes were identical across environments. No numerical correction is needed: the corrected values remain root `c60ce347…`, gate 126/run, 3,438 executions, and 4,124 assertions.

One preliminary timing-wrapper attempt failed honestly because `/usr/bin/time` is unavailable (five exit-127 results, no candidate command executed). The diagnosed rerun used nanosecond wall-clock timestamps. No other retries occurred.
