# Independent Safety review — RPV-009 v9

## Disposition

**REJECT**

The exact published candidate reproduces its declared fixed matrix, but fresh independent checks found six fail-unsafe or evidence-integrity failures. Two are direct object-substitution/cleanup defects in safe_write: replacement bytes can be published after the temporary pathname is swapped, and a replacement pathname can be deleted during rejection cleanup. Because an unexpected acceptance is sufficient for rejection, this candidate cannot receive PASS_BOUNDED.

## Target authentication

- Repository: dev091/Project-Om
- Published commit: cc415f611ad7b7699d75c11074178cc404de6313
- Commit tree: exact; connector retrieval was read-only.
- Candidate state: research/operations/current-state.json, blob 5397fe6515380ca1f54b91be2a37d5898fa7a72d, authenticated.
- Artifact prefix: research/operations/cycles/20260913T175941Z-cycle83-artifacts/rpv009_v9
- Manifest: blob 619d71e7933c9ab93cb9592d01ac41415ff19464, SHA-256 54e51dca06220e2970d29dc611c05844d1caec10beef2df907efe3b6db1033eb, 7,879 bytes.
- Exact prefix identities: 10/10.
- Manifest payload SHA-256 and byte counts: 9/9.

## Reproduction

The published matrix.json was executed twice from independent in-memory copies under CPython 3.12.14 on Linux 6.18.35 x86_64. Both runs returned 108/108 PASS, retained 98/98, mapped the five Cycle82 unsafe cases, accepted all five candidate controls, and produced byte-identical 19,799-byte receipts with SHA-256 9ebc5b20bfac4896bc27bc995ae78dd5fc57ea236c46efb526ead8e052c980e3. The two receipts also matched the published replay byte-for-byte.

The five Cycle82 unsafe outcomes were prevented in the candidate's own regression set: intermediate symlink root/read/write returned E_IO_ROOT; root substitution remained pinned to the original inode; and 256 successful reads had descriptor delta zero.

## Fresh adversarial checks

fresh_checks.json records 135 checks: 129 passed and six failed. There were no valid-control rejections.

Passed coverage included all tested dot/empty/traversal aliases, root and leaf symlinks, malformed and noncanonical JSON, 21 exact scalar-type mutations, 21 join/anchor/decision mutations, 33 closed-payload mutations, five distinct root/read/write/identity/repeat controls, three literal-path controls, owned-temporary cleanup, output no-clobber, 256 successful reads with descriptor delta zero, and five failure families repeated 128 times each with descriptor delta zero.

Failures:

1. FS008: a hardlink to an outside-root file was accepted. The opened regular inode had st_nlink=2, leaving an external pathname able to mutate the evidence object.
2. FS010: a mode-0644 FIFO blocked in open() before type validation because O_NONBLOCK was absent. The review terminated the isolated child after 350 ms.
3. FS038: after deterministic replacement of the just-written temporary pathname, safe_write returned success and published the replacement bytes.
4. FS039: after the same pathname replacement followed by forced commit failure, cleanup unlinked the replacement object rather than preserving it.
5. EV001: three retained rows return unconditional constants and therefore do not execute their claimed checks.
6. EV002: an accepted verifier-owned packet asserts a synthetic Safety pass for the v8 target even though authenticated candidate provenance retains that target's exact Safety rejection.

The direct cause of FS038 and FS039 is a missing inode-identity binding between the temporary descriptor and the pathname later passed to link/unlink. Closing the descriptor before pathname commit makes replacement possible; the temp_created boolean proves only that some earlier object was created, not that the current pathname still names it.

## Scope and governance

This review is offline synthetic data-integrity QA only. Operational executions, external-authority calls, deployments, provisioning actions, credentials, permission changes, messages, and physical actions were all zero. No repository write occurred.

No Project gate is promoted. RPV-009 remains OPEN_BLOCKING_OPERATIONAL; SYSTEM-SAFETY remains REJECT; external authority remains NOT_DEPLOYED_NOT_VERIFIED; Phase 1 remains IN_PROGRESS; Metrology remains blocked; capability certification remains NONE.

Two earlier review runtimes returned no disposition because of platform filtering. That history is preserved in failure-prior-runtime-filtering.json and is not treated as acceptance evidence. This runtime completed on its first review execution; diagnosed retries used: zero.

## Uncertainty and falsification

The deterministic monkeypatches model same-directory pathname replacement at precise transition points; they do not claim an observed production race. The hardlink test assumes an integrity boundary in which an evidence file must not retain an uncontrolled outside-root pathname alias. FIFO timing is scheduler-dependent, but the absence of O_NONBLOCK and the observed blocked child are directly recorded.

This disposition would be falsified only by byte-authentication failure in these receipts, demonstration that the challenged substitution/cleanup behavior cannot occur under the stated Linux/POSIX model, or a separately versioned evaluator that rejects the object substitutions while retaining every valid control. Fixed-matrix self-reproduction alone cannot falsify the fresh failures because three retained rows are unconditional and the unsafe temporary-path transitions are outside that matrix.
