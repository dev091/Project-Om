# Source-body recovery protocol v4 result

Decision: `CANDIDATE_READY_FOR_INDEPENDENT_EXACT_HEAD_SAFETY — NOT ACCEPTED`

Exact source candidate and Cycle79 rejection evidence were authenticated by the supplied repository commit/tree/state and Git blob identities. The rejected v3 result remains preserved.

The v4 bounded execution passed `84/84`: retained v3 attacks `48/48` rejected, Cycle79 contradictory/incomplete regressions `24/24` rejected, and controls `12/12` accepted only as `ACCEPT_RETAIN_UNVERIFIED`. All 12 controls and all 84 case packets have distinct SHA-256 identities. Cycle79 blockers are mapped `10/10`.

Two independently invoked local executions produced byte-identical matrices and receipts. Input symlink, symlinked parent, existing output, output symlink and 1,048,577-byte input probes all failed nonzero; both output sentinels remained byte-identical. The evaluator applies descriptor-relative `O_NOFOLLOW`, atomic no-clobber publication, pre-read `fstat` size enforcement, 256 MiB address-space, 5 CPU-second and 10 wall-second limits.

This is synthetic parser/evidence-integrity testing only. Network, DNS, TLS, rights-authority, external controller, monotonic authority, repository consumer and operational executions are all zero. Source bodies acquired/authenticated remain `0/4`; all four remain `UNAVAILABLE_UNVERIFIED`.

Falsification conditions: any attack acceptance, control rejection/duplication, unbound nested field or raw-byte identity, parser/measurement/time/locator contradiction, path follow/clobber, replay drift, or authenticated-source claim invalidates the candidate. Independent Safety must review the exact published head; Metrology is blocked until that passes. Safety, RPV-009, Vishnu, freeze, Mahesh, Phase 1 and capability gates remain unchanged.
