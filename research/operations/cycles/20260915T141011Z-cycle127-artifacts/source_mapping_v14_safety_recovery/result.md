# Cycle 127 PR #56 mapping v14 independent Safety recovery

Verdict: REJECT_BOUNDED_FORMAT_CONTROL_AND_PRECANONICAL_CALLBACK_FAILURE

- Actual specialist: safety_ethics_governance::skeptic_red_team; runtime /root/cycle127_pr56_safety_recovery.
- The earlier platform-filtered review remains separately failed with zero repository access, tests or findings. This recovery performed no transient retry.
- Frozen target authenticated: PR #56 head f768a39c4a12ffb1e8f7f05a6d77c0158ab20cfd, tree d98cd424b925f3830664f17e48ed4db6600ec32a, manifest blob edda906ffe56fe83fcb8473e61a78c67e720da2b.
- All 26/26 manifest identities matched exact repository bytes. The stored and independently path-byte-sorted canonical preimages matched at 6,703 bytes; root 80423a0868f4e394eb5d7348c18c1edec31eaa04ce18b70b491321921735796e reproduced exactly.
- Supplied v14 suite: 17/17 x2; retained Safety: 339/339 x2; repository gate: 118/118 x2.
- Fresh matrix: 192 x2; per run 158 matched, 28 unsafe accepts and 6 prevalidation callbacks. False rejects, untyped errors, wrong-type hash calls and FD delta were all 0. Receipt bytes were identical across the two environments, so outcome/classification/output drift was 0.
- Cycle 126 drive/colon, Windows reserved-name, trailing dot/space, C0/DEL/C1 and explicit bidi cases now reject typed before PurePosixPath. Valid NFC Unicode, emoji, COM10/LPT10, exact-key, hostile-key and exact value/container cases remain correct.
- C127-SAF-REC-001 (MEDIUM): 28 NFC-stable Unicode Cf format controls outside the explicit bidi set—such as soft hyphen, zero-width joiners, word joiner, BOM and interlinear annotation controls—remain accepted inside authority paths. They can create invisible, visually confusable repository identities.
- C127-SAF-REC-002 (MEDIUM): six invalid separator/relative forms (absolute path, backslash variants, repeated separator and trailing slash variants) call PurePosixPath before typed rejection, contrary to the requested pre-canonicalization ordering.
- Required remediation: reject all Unicode format-control characters or define and test an explicit justified allowlist; move every raw relative/separator/path-form check before NFC and PurePosixPath; preserve the current exact-key and v14 portable-device checks; rerun fresh independent Safety and Metrology reviews against a new frozen head.

This bounded rejection does not reverse the fixed Cycle 126 portable-path cases or exact root reproduction. It does not authenticate or publish missing external source bodies, merge/promote a gate, certify scientific capability or complete Phase 1. Acquisitions and authenticated bodies remain 0/4; Phase 1 remains IN_PROGRESS.
