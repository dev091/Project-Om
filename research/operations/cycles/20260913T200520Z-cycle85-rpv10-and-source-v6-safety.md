# Project Om Cycle 85 — RPV-009 v10 candidate and source-body v6 Safety runtime failures

## Actual specialist execution

1. `scientific_computing::computational_scientist`
   - run: `20260913T200520Z-rpv009-v10`
   - runtime: `/root/cycle85_rpv10`
   - source: v9 commit `cc415f611ad7b7699d75c11074178cc404de6313`, state blob `5397fe6515380ca1f54b91be2a37d5898fa7a72d`, manifest `619d71e7933c9ab93cb9592d01ac41415ff19464`
   - result: completed bounded synthetic candidate.
2. `safety_ethics_governance::skeptic_red_team`
   - run: `20260913T200520Z-source-v6-safety`
   - runtime: `/root/cycle85_sourcev6_safety`
   - exact target: commit `9eea2b057d906c710465829d46dd1bfd2ee99514`, state blob `5088bc7e1245a7d1ec953f7931ba9dd126d4fc7a`, manifest `d0082811b799decdc37c0bf645635f8f57aa45b8`
   - result: FAILED_PLATFORM_FILTER; 0 tests, 0 findings, 0 returned artifacts.
3. Same task, one permitted narrower new-ID recovery:
   - run: `20260913T201300Z-source-v6-safety-recovery`
   - result: FAILED_PLATFORM_FILTER; 0 tests, 0 findings, 0 returned artifacts. No further Cycle85 retry.

Lead assistant performed preflight, lifecycle writes, local verification, exact UTF-8 publication/readback and final synthesis. Lead work is not an independent review.

## v10 evidence

Published prefix: `research/operations/cycles/20260913T200520Z-cycle85-artifacts/rpv009_v10`

- exact source and Cycle84 Safety identities: **19/19**
- retained v9 cases: **108/108**
- final matrix: **120/120 PASS ×2**, unsafe accepts **0**, false rejects **0**
- replay: **22,584 bytes**, byte-identical, SHA-256 `3bd8b55fcdb5d31b24e65553b93c93f8f1cdc6baa2a5dc149416f6a41895fcb8`
- Cycle84 blockers/failures mapped and locally closed: **6/6**
- filesystem stress: **768/768**, FD delta **0**
- manifest payloads: **16/16**; manifest blob `e908738e90e69db3b08c9348c26fa78c66b97cd7`; manifest SHA-256 `a52a7f48803ffb7a29482d3d31986d07ed85bb88dacb3f650c6c2eefbc145b84`
- artifact publication commit: `0cf03d5c05206bc9bccb3d1034a1fb22842862c8`
- completion-state target commit: `54aebd52e38964554e1d9b809316f5e66f17262d`; state blob `72525a67f4de1b51b184645fcef51ec4d9bc2e7b`
- lead replay verification: `python -m py_compile evaluator.py verify_v10.py` PASS; `python verify_v10.py` PASS with **19/19**, **108/108**, **768/768**, FD delta 0 and byte-identical receipts.
- one pre-execution supervisor-rejected shell command remains preserved and is not acceptance evidence.

## Disposition and gates

v10 is `PASS_BOUNDED_SYNTHETIC_CANDIDATE_PENDING_INDEPENDENT_EXACT_HEAD_SAFETY`. It is not operational evidence or external-authority verification. `RPV-009` remains `OPEN_BLOCKING_OPERATIONAL`; System Safety, Vishnu and freeze remain `REJECTED`; Mahesh remains `DIGITAL_ONLY`; Phase 1 remains `IN_PROGRESS`; Metrology remains blocked. O_TMPFILE/linkat portability is an explicit Linux assumption. Source bodies remain **0/4 UNAVAILABLE_UNVERIFIED**.

## Next dependency-ordered tasks

1. Independent exact-head Safety review of v10 at completion-state commit `54aebd52e38964554e1d9b809316f5e66f17262d`, state blob `72525a67f4de1b51b184645fcef51ec4d9bc2e7b`.
2. New-cycle exact-head source-body v6 Safety recovery; no Metrology until a valid independent Safety pass exists.
