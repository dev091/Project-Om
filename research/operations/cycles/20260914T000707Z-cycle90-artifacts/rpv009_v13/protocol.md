# RPV-009 v13 recovery protocol

Scope: bounded local offline-synthetic verification only. No external authority, source body, deployment, credential, permission, message, paid API, operational system, or physical process is accessed.

Exact inputs are the Cycle 89 checkpoint, the immutable v12 candidate package, and the immutable independent Safety rejection. Every source manifest payload is checked for bytes, SHA-256, Git blob, canonical internally recomputed payload root, and byte-identical verification receipts.

The retained v12 evaluator is replayed twice and must match both published v12 replays byte-for-byte. This transitively retains v10 120/120 ×2, v11 17/17 ×2, and v12 fresh 23/23.

The v13 matrix maps every C89 Safety blocker to exact malformed cases and separate valid controls. Artifact records require exactly four fields, strict Python types (`bool` is not `int`), nonblank lowercase SHA-256, lowercase Git blob, safe unique paths, exact local bytes, and an internally recomputed canonical root. Capability rows are shape-checked before unpacking and all malformed rows must return typed `E_CAPABILITY_SCHEMA`.

Candidate publication is forbidden if any source authentication, retained replay, fresh case, determinism, descriptor, time, or output-bound check fails. Independent Safety may begin only after the lead publishes an immutable exact head; Metrology remains blocked until Safety passes.
