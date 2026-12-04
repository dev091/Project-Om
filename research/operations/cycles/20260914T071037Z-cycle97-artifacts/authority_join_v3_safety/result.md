# Cycle 97 authority-join v3 Safety recovery — failed-preserved rejection evidence

- **Lifecycle status:** FAILED_PRESERVED. The initial specialist execution was platform-filtered after its first harness stopped at Unix-socket creation; the single permitted recovery also returned a platform-filtered terminal status. Neither runtime is relabelled completed.
- **Usable bounded evidence:** the recovery specialist nevertheless left an executable independent harness and two byte-identical receipts. Lead replayed that inspected harness twice and obtained the same rejection evidence.
- **Exact target authentication:** commit/tree/parent 3/3; manifest identity 3/3; 18/18 payload identities and 18/18 mode/type checks; payload root `b616da9952b024a565a4ce6d70918d5625ff5c6d28388f5832d855e0c7350c27`.
- **Published candidate replay:** 187/187 twice, byte-identical, 38,310 bytes, SHA-256 `9b98d815a78a1e1f128e1c022b5f0408894f2811afefca9a301b7f8f1da3e58d`.
- **Fresh bounded review:** 87/92 matched; 4 unsafe accepts; 0 false rejects; 1 untyped error; FD delta 0. Recovery receipts are byte-identical, 28,495 bytes, SHA-256 `02609fda5d384e4b0bfc23a63293b488edec7c88d57f7d9918eafa01b778b86d`, exit 1/1.
- **Blockers:** `C97-SAF-V3-001` duplicate JSON members accepted last-wins (2 cases); `C97-SAF-V3-002` mutable 40-character non-hex Git ref accepted; `C97-SAF-V3-003` Windows-drive forward-slash path accepted; `C97-SAF-V3-004` NUL path caused untyped `ValueError`.
- **Platform limitation:** Unix-domain socket creation was denied, so that file-kind case was not executed. The earlier socket-stopped receipts remain preserved separately.
- **Gate discipline:** mappings/authenticated/publishable source bodies remain 0/4; raw publication/gate promotion 0; Phase 1 remains IN_PROGRESS. This evidence rejects v3 for remediation purposes but does not constitute a successful independent Safety completion.

