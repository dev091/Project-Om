# Cycle143 Brahma contract-v10 recovery candidate

## Disposition

`CANDIDATE_ONLY_AWAITING_INDEPENDENT_REVIEW`. This implementation does not amend or relabel the Cycle142 Safety and Metrology rejections of PR #71.

## Reproduced blockers

Against exact PR #71 head `14708e4803c020aa9193afca30e4fbc9aa0206c0`, the Cycle142 Safety matrix reproduced twice at 12/20 invalid rejected, eight unsafe accepts and three premature bounded Git operations per run. Missing trusted leaf and parent probes separately reproduced two raw `FileNotFoundError` outcomes per run.

## Recovery

The loader now prevalidates both target and authority roots before the first Git subprocess, recursively rejects symlinks or special files under `.git/refs` and `.git/objects`, and directly validates `objects/info`, `objects/pack`, and `refs`. Portable-path policy rejects Windows device names, non-NFC strings, Unicode line/paragraph separators, controls and format characters. Missing trusted parents or leaves produce stable `ValueError` diagnostics.

## Execution evidence

- Fresh Cycle142 Safety matrix: 20/20 invalid rejected, 2/2 controls accepted, zero unsafe accepts, false rejects, untyped errors or premature Git calls, twice with identical JSON.
- Missing-path probes: 2/2 typed rejections per run, twice.
- Retained replays: historical 54/54 with 6/6 controls, implementation 15/15 with 6/6 controls, and independent 52/52 with 5/5 controls, all twice with zero drift.
- Tests: focused 5/5, affected 62/62, startup 3/3 and full 246/246, twice. `compileall` produced zero errors twice.
- Safe-water output remained byte-identical to the checked golden: 7,424 bytes, SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.

## Boundary

Phase 1 remains `IN_PROGRESS`; authenticated external source bodies remain `0/4`. Isotope/sample identity, minimum electricity, upstream resources, device feasibility and solver validity remain explicit unknowns. Vishnu remains `REJECTED`, Mahesh remains `DIGITAL_ONLY`, promotions remain `0`, and no physical, scientific or institutional capability is claimed. Fresh exact-head Safety and Metrology reviews are still required.
