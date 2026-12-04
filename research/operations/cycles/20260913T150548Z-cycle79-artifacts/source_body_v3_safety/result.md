# Source-body v3 Safety result

Decision: `REJECT`

Exact target authentication passed: commit/tree/state `3/3`, artifact identities `8/8`, manifest payloads `7/7`. Baseline replay reproduced `60/60` twice with byte-identical receipts.

Fresh review executed `32` cases: controls `4/4`; direct promotion attempts `4/4` rejected; contradictory or incomplete evidence paths `24/24` were accepted as `ACCEPT_RETAIN_UNVERIFIED`. No case produced `AVAILABLE_AUTHENTICATED`, but the accepted packets expose unbound raw request/DNS/TLS/parser/rights/locator/nested metadata paths. Declared controls were only `4/12` unique packets. Malformed/empty/deleted/duplicate/oversize matrices failed nonzero, while input symlink, existing-output clobber, and output-symlink clobber each returned exit `0`.

Blocking findings: `10`. Operational executions `0`; external calls `0`; bodies acquired/authenticated `0/4`. All four bodies remain `UNAVAILABLE_UNVERIFIED`. This result does not clear Safety, Metrology, RPV-009, Vishnu, freeze, Mahesh, Phase 1, or capability gates.

