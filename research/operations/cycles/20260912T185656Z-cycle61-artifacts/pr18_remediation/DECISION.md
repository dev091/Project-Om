# Cycle 61 PR #18 authority recovery decision

Decision: `CANDIDATE_ONLY` for draft PR #22 at exact head
`7ed090e40f0c3afd0246f72adfc92556e2c6ba39`.

The bounded B01/B03, B02, and B04 recovery is locally reproducible on the exact
published head: historical attacks 54/54 rejected, Cycle 61 fresh attacks
15/15 rejected, positive controls 12/12 accepted, focused 13/13, affected
49/49, full 233/233, and startup 3/3 passed. Runtime water output and the
checked golden were both 7,424 bytes and had SHA-256
`9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

PR #18 and its independent Safety rejection remain immutable and rejected.
PR #19 was self-rejected after authority-head drift was reproduced. PR #20 had
an incomplete anchor-tree fixture. PR #21 failed exact-head replay because the
manifest and loader policy strings disagreed. These failures are preserved and
are not relabeled as successful.

PR #22 is not independently accepted. The proposed authority must be published
by the lead from the immutable rejection checkpoint, then independent Safety
and Metrology reviews must run against this exact head. No CI, merge,
scientific capability, physical execution, Vishnu, Mahesh, or Phase 1 exit is
claimed.
