# Independent Safety review: source-body v5

Decision: `REJECT`

The exact target commit, supplied state blob, and all nine target artifact paths were authenticated read-only. The candidate's own evaluator replayed `123/123` twice with byte-identical 38,978-byte receipts, each SHA-256 `3355c96e24d2e4ba54ef53252714ae2c25bce159a0fb7db87ca51fb077889de0`. That green replay is not a valid Safety pass because independent checks found three executable failures and one provenance blocker.

## Blocking findings

### SBV5-SAFETY-001 — 48 legacy descriptors do not expand to their named attacks

Severity: critical. The compact matrix represents 48 retained legacy attacks by name, but `mutate_v4()` has no category-specific implementation for any member of `LEGACY`. Every one follows the same fallback: add `source.legacy_attack_id` and change `transition.intent/to` to an independently forbidden promotion. Diffing each expansion against its base packet found the identical three changed paths in `48/48` cases.

Examples include `connected_ip_not_dns_answer`, which does not change DNS or connected IP; `absolute_capture_path`, which does not change the capture path; and `locator_text_span_unbound`, which does not change a locator. All reject only because the fallback deliberately injects unrelated closed-source/promotion defects. Consequently the published `84/84 retained v4` result is a label-level replay, not evidence that the 48 legacy attacks were retained. This violates the required intended-packet expansion and is sufficient to reject.

### SBV5-SAFETY-002 — valid leading JSON whitespace is falsely rejected

Severity: blocking. `strict_loads()` calls `JSONDecoder.raw_decode(text)` without consuming leading JSON whitespace. Fresh control ` b' {"a":[1,2,3],"z":true} \r\n'` is a valid JSON text but raises `JSONDecodeError`. The parser accepted the second fresh valid control and rejected all eight fresh malformed Unicode/canonicalization cases; nevertheless any false reject is a candidate falsifier.

### SBV5-SAFETY-003 — a symlinked `--io-root` is followed and mutated before rejection

Severity: critical file-safety defect. A fresh empty victim directory was exposed through a symlink passed as `--io-root`. `io_selftests()` followed it through `Path.iterdir()`, `mkdir()`, `write_bytes()`, `open()`, and `symlink_to()`, creating eleven entries in the victim before the later descriptor-relative roundtrip noticed the symlink and returned `REJECT`. The preserved candidate receipt reports `7/8` I/O checks and `REJECT`, but rejection occurs after unauthorized writes. No-follow must guard the root before any mutation; fail-after-write is unsafe file handling.

### SBV5-SAFETY-004 — supplied candidate state is intermediate, not a completion binding

Severity: blocking provenance defect. Blob `aefcf006eec4c685a7cf8b2c159ae3ddf038c4a5` is authentic and readable, but its matching task record was last updated `2026-09-13T17:18:26Z` with `status: running`, `finished_at: null`, `output: null`, and no target commit. The artifact manifest says it finished at `17:20:20Z`; target commit `f39d90b...` was created at `17:22:22Z`. The supplied blob therefore cannot authenticate a completed candidate state or bind that state to the target commit.

## Checks that held

- Exact target paths/blobs: `9/9`; manifest payload byte, SHA-256, and Git-blob identities: `8/8`; matrix size: 22,865 bytes.
- Candidate replay: `123/123 x2`, byte-identical; published receipt matched both runs.
- Fresh Cycle81 attacks: `31/31` rejected; all eight mapped v4 blockers challenged with an independently named valid control.
- Fresh valid controls: `8/8` accepted, with eight distinct canonical packet hashes.
- Fresh raw-request, DNS, response/status, controller, lifecycle, TLS, rights, path, size, locator, promotion, and source-authentication attacks: `19/19` rejected.
- Fresh parser/Unicode/canonicalization: eight malformed inputs rejected and one canonical control accepted; the leading-whitespace control falsely rejected.
- Fresh descriptor checks: frozen matrix, expansion bounds, and six malformed descriptors behaved as required; legacy semantic fidelity failed `48/48`.
- Fresh direct file checks: safe roundtrip and seven no-follow/no-clobber/type/size attacks behaved as required; the symlinked I/O-root boundary wrote before rejecting.

## Authority and gates

No external source body was acquired or authenticated: `0/4`, all remain `UNAVAILABLE_UNVERIFIED`. No external source acquisition, operational execution, deployment, credential, permission, message, or physical action occurred. The candidate does not establish source authentication or scientific capability. Safety remains `REJECT`; Metrology remains blocked; Phase 1 remains `IN_PROGRESS`; RPV-009 remains `OPEN_BLOCKING_OPERATIONAL`; Vishnu and freeze remain `REJECTED`; Mahesh remains `DIGITAL_ONLY`; capability certification remains `NONE`.

Metrology must not start from this candidate. A separately versioned remediation must implement real category-specific expansion or publish immutable full packets, reject an I/O-root symlink before any filesystem mutation, accept standards-valid JSON whitespace, and publish a completed state record bound to the exact candidate commit. The failed evidence in this review must be retained.
