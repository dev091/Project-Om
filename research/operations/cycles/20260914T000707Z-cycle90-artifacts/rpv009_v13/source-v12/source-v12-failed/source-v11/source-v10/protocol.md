# RPV-009 v10 — offline synthetic remediation protocol

## Scope and disposition boundary

This candidate is local, deterministic data-integrity QA only. It does not call or provision an external authority, use production credentials, deploy software, send messages, perform physical work, close RPV-009, or promote any Phase 1 gate. A local PASS means only that this fixed synthetic candidate satisfied its declared matrix. Independent exact-head Safety and, only after Safety passes, Metrology remain required.

## Exact authenticated inputs

- v9 candidate commit: `cc415f611ad7b7699d75c11074178cc404de6313`
- v9 state blob: `5397fe6515380ca1f54b91be2a37d5898fa7a72d`
- v9 manifest blob: `619d71e7933c9ab93cb9592d01ac41415ff19464`
- Cycle84 Safety manifest blob: `cb076348591a3718a7785531ca5949b968e74bd2`
- Cycle84 Safety decision: `REJECT`, with 129/135 fresh checks and six blockers.

The verifier recomputes Git blob identities for the state, all ten v9 prefix objects, and all eight Cycle84 Safety objects. Result: 19/19 exact local identities authenticated. This does not turn missing external evidence into authenticated evidence.

## Six-blocker closure hypothesis

1. `B01_HARDLINK_IDENTITY_SUBSTITUTION`: a readable evidence leaf must be a mode-0644 regular file with link count exactly one. A hardlink with an outside-root alias rejects `E_INPUT_FILE`.
2. `B02_FIFO_LEAF_BLOCKS_BEFORE_TYPE_CHECK`: leaf opens include `O_NONBLOCK`; descriptor metadata is checked before reading. A FIFO rejects `E_INPUT_FILE` without waiting for a writer.
3. `B03_TEMP_OBJECT_SUBSTITUTION_ACCEPTED`: writes use Linux `O_TMPFILE`, retain the created descriptor, and publish that inode with `linkat(AT_EMPTY_PATH)`. No mutable temporary pathname supplies publication bytes.
4. `B04_CLEANUP_UNLINKS_SUBSTITUTED_OBJECT`: failed publication closes the anonymous descriptor. It never unlinks a named temporary pathname, so a foreign sentinel cannot be removed by cleanup.
5. `B05_UNCONDITIONAL_RETAINED_OUTCOMES`: retained rows `RPV7-H021/022/023` execute packet diversity, proof resolution, and a real symlink-output no-clobber test. A dedicated regression calls all three.
6. `B06_CONTRADICTORY_SYNTHETIC_REVIEW_SEMANTICS`: accepted synthetic packets retain Cycle84 Safety `REJECT`; downstream Metrology is `BLOCKED`. No synthetic Safety pass overwrites authenticated rejection history.

## Matrix and controls

The v10 matrix retains 108/108 v9 case IDs and adds six blocker regressions plus six distinct valid controls. Both executions produced 120/120 PASS with zero unsafe accepts and zero false rejects. The verifier additionally ran 128 repetitions for each of four filesystem blocker families and 256 descriptor-write controls: 768 executions total with descriptor delta zero.

## Exact replay commands

Executed from the assigned output directory on CPython 3.12.14 / Linux 6.18.35 x86_64:

1. `python -m py_compile evaluator.py verify_v10.py`
2. `mkdir -m 700 final-run1 final-run2`
3. `python evaluator.py emit-matrix --io-root final-run1 --output matrix.json`
4. `python evaluator.py execute --io-root final-run1 --matrix matrix.json --output replay.json`
5. `cp final-run1/matrix.json final-run2/matrix.json`
6. `python evaluator.py execute --io-root final-run2 --matrix matrix.json --output replay.json`
7. `python verify_v10.py`

The two 22,584-byte replay receipts are byte-identical with SHA-256 `3bd8b55fcdb5d31b24e65553b93c93f8f1cdc6baa2a5dc149416f6a41895fcb8`.

## Assumptions, uncertainty, and falsifiers

Assumptions: Linux supplies `O_TMPFILE`, `linkat(AT_EMPTY_PATH)`, descriptor-relative operations, `/proc/self/fd`, and the tested ownership/mode semantics. Evidence roots are current-UID owned and mode 0700. Link-count-one is a conservative local evidence policy, not a general statement about all safe files.

Uncertainty: hostile-kernel behavior, non-Linux portability, mounted filesystems without anonymous temporary-file support, and races after publication are not established by this matrix. No real authority, source body, production credential, service, or physical system was exercised.

Falsifiers: any input identity mismatch; any v9 case missing or non-executable; any hardlink/FIFO unsafe acceptance; any publication of bytes not bound to the created descriptor; any cleanup deletion of a foreign pathname; any synthetic Safety-pass relation that contradicts authenticated `REJECT`; any nonzero descriptor delta; any replay mismatch; or any nonzero operational/external/deployment/provisioning count.
