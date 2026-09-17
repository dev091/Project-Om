# Source-body shared-key mapping v16 result

Verdict: TESTED CANDIDATE; independent review required.

C128-MET-001 is reproduced and corrected without trusting the stale declared gate count. The v16 loader authenticates the exact repository-backed Cycle128 retained receipt, binds two exact command/run/log/candidate receipts, parses the executed test count from each successful log, requires agreement, and derives 3,438 executions / 4,124 assertions from the observed 126-case gate. Missing, malformed, duplicated, forged, stale, conflicting, non-exact, negative and huge inputs fail with `CountProvenanceError` before arithmetic.

Evidence on source commit `921081973d39c380ccfdd92c2edb98348bd89d89`: focused v12-v16 64/64 twice; fresh v16 count suite 17/17 twice; Cycle127 boundary 192/192 twice; retained Safety339 339/339 twice; candidate repository gate 143/143 twice after one diagnosed exact-checkout reconstruction retry; compileall twice. All behavior/failure counters were zero. Initial failed attempts are retained in `initial-failures.md`.

Limitations: this candidate does not authenticate missing external source bodies, acquire any of the 0/4 bodies, clear Phase 1, certify scientific capability, merge, promote, or modify PR57. The 3,438/4,124 correction belongs only to exact PR57 evidence; the v16 candidate's 143-test gate is separate validation evidence. Fresh independent Safety and Metrology review of the frozen PR58 head remain mandatory.
