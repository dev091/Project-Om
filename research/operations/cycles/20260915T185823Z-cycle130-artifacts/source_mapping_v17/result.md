# Source-body shared-key mapping v17 result

Verdict: **TESTED RECOVERY; independent review required**.

V17 preserves the exact rejected Cycle129 metrology result and fixes its stable findings in a separately versioned boundary. Historical repository-gate evidence is now pinned to the exact Cycle129 execution commit/tree, exact `tests` tree, command hash, log/run/path identities, and exact PR57 candidate identity. The parser accepts only one fully anchored canonical positive unittest transcript with a standalone `OK` and `exit_code=0`. The outer pair set, every exact tuple/cardinality, and both exact byte elements are checked before destructuring, so scalar, list, short, long, subclass, and wrong-byte forms produce stable `CountProvenanceError`s.

The corrected existing-module focus passed 83/83 twice; v17 passed 19/19 twice; Cycle127 passed 192/192 twice with every failure counter zero; Safety339 passed 339/339 twice with every failure counter zero; accounting returned 126/run, 3,438 executions, and 4,124 assertions twice; the full repository passed 162/162 twice; and compileall exited 0 twice. Commands, hashes, timings, counters, and the preliminary dependency failure are retained.

Limitations: Phase 1 remains IN_PROGRESS, authenticated source-body acquisitions remain 0/4, and promotions remain zero. This candidate does not authenticate or publish raw source bodies, certify scientific capability, merge, deploy, send external messages, or modify PR58/prior branches/operations state. Independent Safety and Metrology review remain mandatory.
