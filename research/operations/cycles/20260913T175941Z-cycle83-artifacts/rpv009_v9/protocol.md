# RPV-009 operational-evidence protocol v9 — bounded synthetic filesystem recovery

## Scope and immutable source

This artifact is an offline deterministic integrity test only. It performs no operational authority execution, external call, network access, deployment, provisioning, credential-store access, permission change outside its local fixtures, physical action, or source-body authentication. Fixture HMAC keys and packets are test doubles and cannot establish production authority.

The exact v8 candidate is repository `dev091/Project-Om`, commit `436fa0a3c5dfe6dc3b8b4abfa30fc6768c80d2e4`, candidate-state blob `f74ff226f8f4bd032fd78a04e163af87bc4ceef0`, artifact prefix `research/operations/cycles/20260913T170355Z-cycle82-artifacts/rpv009_v8`, and manifest blob `b2d79cd5b5122658661340cde8860f849ffc10fb`. The independent Cycle82 Safety rejection at `research/operations/cycles/20260913T170355Z-cycle82-artifacts/rpv009_v8_safety` remains authoritative and is bound by review/fresh/result/manifest blobs `ca8c6bb86997b04ca53ee760a2a4a701c2e0b2ef` / `35e9735af5a401b22eea513a46102403baadbd28` / `214dac90e5cf52fa70e59053d0f9ee5d0747f343` / `e9cca6d92d09991c11d05dc4c0997f4747791c62`.

Repository-connector retrieval authenticated the exact commit and candidate-state blob. Local Git-object recomputation authenticated the source manifest and all four named Safety artifacts byte-for-byte against those blob identities.

## Falsifiable hypothesis

Within the closed synthetic universe, v9 retains all 98 v8 cases; rejects all three intermediate-parent symlink variants; continues to use the originally validated root after deterministic pathname substitution; has a zero descriptor delta after 256 repeated reads; accepts five distinct valid I/O controls; produces byte-identical receipts across two clean final runs; and fails closed on every retained malformed packet, JSON value, and unsafe filesystem state. This does not imply operational readiness.

## Verifier-owned exact model

The evaluator owns the exact target, 16 valid variants, 33 ordered record identities and kinds, closed packet and record fields, canonical UTF-8 JSON, request/runtime/result/revocation/review joins, fixed counter schedule, replay epochs and roots, nonce and transaction derivation, policy/clock/credential state, signer roles, review ordering, case matrix, expectations, and limits. Caller-consistent re-signing cannot change those values.

Every equality-sensitive scalar is validated by exact JSON type before value comparison. Canonical-byte equality is used for closed objects. The strict parser recursively rejects UTF-8 errors, duplicate keys, nonfinite numbers, non-NFC strings, and all lone surrogate code points before semantic use.

## Closed case universe and Safety mapping

The v8 matrix's 98 cases are retained unchanged in substance: 16 packet controls, 67 attacks, nine parser negatives, and six I/O negatives. V9 adds exactly five Cycle82 regressions and five distinct valid I/O controls, for 108 total outcomes: 16 packet controls, 67 attacks, nine parser negatives, 11 I/O negatives/regressions, and five I/O controls.

The mapping is exhaustive:

- `C82-RPV8-SAF-001` / `C82-V8-IO01..03` map to `RPV9-IO07..09`, separately exercising root validation, read, and write through an intermediate symlink.
- `C82-RPV8-SAF-002` / `C82-V8-IO04` maps to `RPV9-IO10`, which opens and validates the original root, swaps its pathname with a mode-`0755` directory, and proves descriptor-relative reading remains pinned to the original inode.
- `C82-RPV8-SAF-003` / `C82-V8-IO05` maps to `RPV9-IO11`, which performs 256 successful reads and requires exact pre/post `/proc/self/fd` equality.

`RPV9-IOC01..05` are distinct valid controls for nested-root validation, nested read, nested no-clobber write, repeatable root identity, and repeated successful reads.

## Descriptor-relative bounded I/O

Root acquisition starts from an opened `/` descriptor for absolute paths or an opened `.` descriptor for relative paths. Every nonempty component is opened relative to its already-open parent using `O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC`. Empty, `.` and `..` components are rejected. The prior descriptor is closed immediately after the child descriptor opens. Any failure closes the current descriptor.

The final root descriptor is validated with `fstat` for directory type, current-user ownership, and exact mode `0700`. There is no pathname `lstat` followed by a separate root open. The exact descriptor whose identity and mode were validated is passed to all leaf operations, so pathname replacement cannot substitute a different root. `safe_root`, `safe_read`, and `safe_write` close that root descriptor in `finally` blocks; child and temporary descriptors are also closed in `finally` blocks on success and failure.

Input uses descriptor-relative `O_NOFOLLOW | O_CLOEXEC`, requires a mode-`0644` regular file, and is capped at 1,048,576 bytes before and during read. Output uses a descriptor-relative new mode-`0600` temporary file, bounded writes, file `fsync`, mode `0644`, a no-follow hard-link no-clobber commit, cleanup, and directory `fsync`. Existing sentinels remain unchanged.

## Reproduction and limits

The directory passed as `--io-root` must itself be current-user-owned and mode `0700`; `--matrix` and `--output` are single safe leaf names. Generate with `python3 evaluator.py emit-matrix --io-root <root> --output matrix.json`, then execute with `python3 evaluator.py execute --io-root <root> --matrix matrix.json --output replay.json`. Output creation is no-clobber.

Limits are CPU 5 seconds, wall 10 seconds, input 1,048,576 bytes, output 1,048,576 bytes, 64 records, and zero external calls.

## Acceptance, uncertainty, and falsifiers

Candidate acceptance requires both final runs to be byte-identical and each to report `108/108 PASS`: retained v8 `98/98`, five Safety regressions `5/5`, five fresh controls `5/5`, unsafe accepts `0`, false rejects `0`, FD delta `0` after 256 reads, and operational/external/deployment/provisioning counts `0/0/0/0`.

Uncertainty remains that an independent Safety review can identify a new I/O or semantic edge outside this fixed matrix. This packet does not test adversarial kernel behavior, hostile same-UID mutation of an already-open inode, non-Linux platforms lacking the required descriptor flags, deployed service behavior, real credentials, external-authority availability, or physical/scientific capability. Any source identity mismatch, intermediate symlink acceptance, substituted-root read, nonzero repeated-read FD delta, malformed evidence acceptance, false rejection, receipt mismatch, or nonzero external/operational action falsifies this candidate.

Even after bounded success, `RPV-009` remains `OPEN_BLOCKING_OPERATIONAL`; external authority stays `NOT_DEPLOYED_NOT_VERIFIED`; positive path stays `TEST_DOUBLE_ONLY`; Phase 1 stays `IN_PROGRESS`; system Safety/Vishnu/freeze stay `REJECTED`; Mahesh stays `DIGITAL_ONLY`; Metrology remains blocked pending a new independent exact-head Safety pass; capability certification remains `NONE`.
