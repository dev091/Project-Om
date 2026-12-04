# Project Om RPV-009 operational-evidence protocol v4

## Scope and decision boundary

This separately versioned recovery addresses the exact Cycle 76 RPV-009 v3
Safety rejection at operations commit
`20234023ee7f12e79d5c9b4836f42c7490ca3e97`. The source review, attack,
result and manifest blobs are respectively
`29c774744c38d5fba3e38bb494e9a3b50a6d4348`,
`2edc93fa93c9e8c9de1351bcfefae6f40a20cd2c`,
`97a6b5f836c68f6cd68cc03e4476cc3daa853f92` and
`7a93e32a4e3e91e7a32a0c18aa545b93eed6c0cb`.

V4 is a bounded, deterministic **synthetic evaluator candidate**. It makes no
external-authority or operational call and does not prove deployment, source
authentication, scientific capability, or physical execution. The decision is
`PASS_BOUNDED_SYNTHETIC_EVALUATOR_PENDING_INDEPENDENT_SAFETY` only. RPV-009
remains `OPEN_BLOCKING_OPERATIONAL`; system Safety remains `REJECT`; the
external authority is `NOT_DEPLOYED_NOT_VERIFIED`; positive path remains
`TEST_DOUBLE_ONLY`; source bodies remain `UNAVAILABLE_UNVERIFIED`; Phase 1 is
`IN_PROGRESS`; Vishnu/freeze remain `REJECTED`; Mahesh remains `DIGITAL_ONLY`;
capability certification is `NONE`.

## Frozen executable authority

`verify_rpv009_v4.py` is the sole evaluator and fixture generator. Its SHA-256
is embedded in the matrix, every valid signed operation, and the execution
receipt. The evaluator refuses a matrix or packet naming another source hash.
It has two bounded commands:

1. `emit-matrix`: deterministically emits complete packet bytes for 12 controls,
   24 v3-regression attacks, and eight raw parser negatives.
2. `execute`: authenticates matrix/fixture identities, evaluates every case in a
   stable first-failure order, and emits a deterministic receipt capped at
   1,048,576 bytes.

Maximum packet size is 1,048,576 bytes, maximum record count is 64, maximum
receipt size is 1,048,576 bytes, CPU limit is 5 seconds and wall-clock alarm is
10 seconds. There is no network code. Test keys are deterministic local fixture
keys and must never be accepted as external authority identities.

## Strict canonical input

The evaluator measures transport bytes before decoding, requires UTF-8 JSON,
rejects duplicate keys at every depth, rejects `NaN`, positive/negative
infinity, and applies a recursive post-parse finiteness check that catches
overflow such as `1e9999`. JSON output is canonical UTF-8 with lexicographically
sorted keys and no insignificant whitespace. Base64url is unpadded, shortest,
and decode/re-encode identical. Record byte length and SHA-256 are recomputed.
Decimal integers are canonical unsigned strings and checked at or below
`2^64-1`. UTC timestamps use exact second precision and are parsed as real
Gregorian dates.

## Closed packet and byte universe

The outer packet has exactly five fields: schema version, exact target, sorted
records, manifest record IDs and signed-message record ID. Packet policy,
posture, inline messages, caller adapters and authentication flags are invalid
additional fields. Each evidentiary message appears exactly once as canonical
bytes in a record. Record IDs are unique and sorted; the manifest must be the
same ordered set; every record contains exact kind, canonical bytes, byte count
and SHA-256. Conflicting inline and record representations cannot be supplied.

The outer, signed-operation and both review targets must byte-for-byte equal the
verifier-owned allowed target: repository, commit, tree, relative path, mode,
blob and byte count. Target paths are canonical relative POSIX paths without
empty, dot, dot-dot, absolute, traversal or backslash components.

## Typed signatures, credentials and verifier-owned policy

Every signature covers the full object `{type, signer_key_id, payload}` under
domain `PROJECT-OM-RPV009-V4\0` and Ed25519. The signed operation payload
includes the ordered credential record selection, issuer serial, exact target,
policy identity, evaluator source hash, runtime/profile record IDs, clock,
witnesses, replay/proofs, revocation snapshots, ordered review publications and
reason-specific revalidations. There is no unsigned authorization wrapper.

The root key, Safety/Metrology keys, two witness tuples, platform-profile hash,
revocation roots, replay rollback floor, policy ID and exact allowed target are
constructed by the verifier, never read from the packet. The leaf-first chain
must be exactly `cred-leaf, cred-root`; signatures, issuer/subject joins, roles,
serial, path constraints and signed-counter validity are checked. Caller policy
or posture fields fail closed.

## Runtime and platform identity

The platform profile is a closed typed object covering ABI, UTF-8 NFC path
semantics, case sensitivity, `openat2` resolution flags, forbidden names,
read-only mounts and empty network namespace. Its exact bytes must hash to the
verifier-owned profile pin. The closed runtime manifest enumerates argv, cwd,
allowlisted environment, mounts, load objects with path/mode/hash/bytes,
loader-audit digest, `/proc` maps digest and network namespace. Opaque or altered
profiles/manifests reject. This candidate validates only synthetic declared
objects; it does not inspect or certify a production host.

## Witness, replay, proof, revocation and nonrollback invariants

Exactly two witness tuples must equal verifier policy and have pairwise-distinct
IDs, public keys, administrative domains and prior pins. Replay transitions are
exactly `RESERVE`, `CONSUME`, `RESTORE`; every prior epoch/hash equals the
previous accepted state, every new epoch increments by one, nonce/transaction
and ordered witness quorum remain fixed, and the initial epoch equals the
verifier-owned rollback floor. Reviewer pin equals final epoch.

Restore proofs are exactly one `RESTORE_INCLUSION` and one
`REVIEWER_PIN_CONSISTENCY`, with distinct IDs and exact final epoch/root. V0 and
V1 revocation snapshots have fixed order and verifier-pinned roots. Ordered
serial, status and proof arrays have identical non-zero cardinality; serials
match the selected credential chain; every status is `GOOD`; proof IDs are
unique; V0 is before and V1 after the operation counter.

## Authenticated review order and revalidation

Safety and Metrology publications are separate canonical records signed by
verifier-owned role keys. Each binds the exact target, review-start hash, result
hash, role, decision, sequence and valid publication time. Safety must be first.
Metrology must name the exact SHA-256 of the Safety publication record.

Revalidation is an ordered set of three reason-specific records:

- `CLOCK_ADVANCE` requires a fresh signed clock-evidence record;
- `REVOCATION_REFRESH` requires a fresh signed revocation-evidence record; and
- `POLICY_SUPERSESSION_CHECK` requires a fresh signed policy-evidence record.

Each record is root-signed, uniquely linked and has a counter later than the
operation. Missing, swapped, stale or mismatched evidence rejects. These
synthetic records cannot upgrade any retained gate.

## Executed regression contract

The fixture matrix contains 25 unique defined operators: one no-op control and
24 mutation operators, one for every `C76-V3-F001` through `C76-V3-F024`.
Controls are 12 full valid packet byte strings, one mapped to each
`C76-RPV3-001` through `C76-RPV3-012`; they are not metadata fragments. All
fixture byte counts and SHA-256 values are checked before evaluation. Eight raw
parser fixtures cover four duplicate-key and four non-finite cases.

The bounded run executed 44/44 cases: 12/12 controls accepted, 24/24 attacks
rejected at their declared first-failure codes, and 8/8 parser negatives
rejected; unsafe accepts 0 and false rejects 0. A second identical invocation
produced a byte-identical receipt. These are synthetic evaluator results, not
operational authority evidence.

## Falsification and next dependency

Independent Safety must authenticate the exact published evaluator, policy,
schema, fixtures, closure map and receipt, reproduce all 44 cases, and add fresh
attacks. Any undefined operator, identity drift, unsafe accept, false reject,
non-deterministic receipt, caller-controlled trust, or incomplete valid control
rejects v4. Even a bounded Safety pass cannot close RPV-009 until an authorized,
immutable, independently administered external authority and production
evidence consumer perform the required real executions and independent
Metrology reproduces them.
