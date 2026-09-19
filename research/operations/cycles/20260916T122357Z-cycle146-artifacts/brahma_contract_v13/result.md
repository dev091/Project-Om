# Cycle146 Brahma contract-v13 recovery candidate

Status: **CANDIDATE PASS; independent exact-head review required**.

The implementation reproduced the frozen PR #74 Safety rejection twice (12 unexpected accepts and one raw untyped error per 27-case run), then added pre-operation validation for portable-host forbidden characters and reserved alternate-stream spellings, Unicode bidi/default-ignorable controls, non-finite JSON constants, and lone-surrogate canonicalization failures.

Post-fix evidence passed twice: Cycle145 fresh 27/27, Cycle144 fresh 29/29, historical 54/54 with 6/6 controls, implementation 15/15 with 6/6 controls, independent 52/52 with 5/5 controls, focused 25/25, affected 82/82, startup 3/3, and repository full 266/266. Compileall emitted zero errors. Safe-water output remained byte-identical at 7,424 bytes with SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

One transient host-library failure interrupted the second historical replay; it was diagnosed as execution-environment failure and the single allowed recovery passed 54/54 with zero unsafe accepts or false rejects.

Phase 1 remains `IN_PROGRESS`; external bodies remain `0/4`; Vishnu remains `REJECTED`; Mahesh remains `DIGITAL_ONLY`; promotions remain `0`. No merge, authority, physical execution, deployment, or capability claim is made.
