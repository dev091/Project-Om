# Result

`RECOVERY_COMPLETE_WITH_SPLIT_DISPOSITION`

- Source-body v6 Safety: `PASS_BOUNDED` confirmed for exact synthetic document/schema/file-integrity scope. Exact target 13/13, payloads 12/12, replay 123/123 x2 byte-identical, fresh 32/32, legacy identities 48/48, parser 7/7, I/O 4/4, unsafe accepts 0, false rejects 0.
- RPV-009 v10 Safety: `REJECT` confirmed. Exact target 17/17, payloads 16/16, replay 120/120 x2 byte-identical, fresh 8/13, unsafe accepts 4, unhandled portability outcomes 1, false rejects 0, blockers 5.
- Cycle 86 lead-caused post-manifest payload regeneration remains a failed publication and is not relabeled.
- Source bodies: 0/4 `UNAVAILABLE_UNVERIFIED`.
- Operational/external/deployment/provisioning/gate-promotion counts: 0.
- Gate changes: 0. No Metrology started. RPV-009, Vishnu, freeze, Mahesh, and Phase 1 states remain unchanged.
