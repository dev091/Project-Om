# Project Om RPV-009 operational-evidence protocol v3

## Scope and retained gates

This separately versioned deployment-free recovery candidate addresses the exact
Cycle 75 v2 Safety evidence at operations commit abdb763946fcdaf62560e0b3773ac6fa24fe0054. Decision:
PASS_BOUNDED_PROTOCOL_ONLY_PENDING_INDEPENDENT_SAFETY. It is not authority
evidence or capability certification. RPV-009 remains OPEN_BLOCKING_OPERATIONAL;
system Safety remains REJECT; external authority NOT_DEPLOYED_NOT_VERIFIED;
positive path TEST_DOUBLE_ONLY; source bodies UNAVAILABLE_UNVERIFIED; Phase 1
IN_PROGRESS; Vishnu/freeze REJECTED; Mahesh DIGITAL_ONLY; certification NONE.

## Single verifier and first-failure order

The sole entrypoint is verify_rpv009_v3(raw_packet_bytes, verifier_policy_bytes,
verifier_prior_state_bytes). It: (1) measures transport bytes before decode and
rejects over 16,777,216; (2) strict-parses UTF-8 JSON, rejecting duplicate keys
and non-finite numbers; (3) validates the selected closed schema; (4) requires
unpadded shortest base64url by decode/re-encode equality; (5) recomputes length,
SHA-256 and optional Git blob; (6) proves manifest/record/reference bijection;
(7) validates unique credentials and typed signatures; (8) validates verifier
clock monotonicity; (9) binds authorization/challenge/target/attestation; (10)
validates platform, path and full load set; (11) validates replay CAS/quorum/
restore; (12) validates proof counts and RFC6962; (13) validates witness roots,
admin domains, prior pins and gossip; (14) validates V0/V1 revocation; and (15)
recomputes run/output hashes and emits a verifier-owned receipt. The lowest
numbered failing step is the only oracle code. Caller authenticated, matching,
committed, independent and executed booleans are forbidden.

## Typed signed bytes and projection

Every signature covers the entire typed payload. Signing bytes are ASCII
PROJECT-OM-RPV009-V3 followed by a zero byte, u32be message-type length,
message-type UTF-8, u64be canonical-payload length and canonical payload. Ed25519
is the sole suite. Canonical payload uses the RFC 8785 object/string subset, with
all quantities as canonical decimal strings; floats, negative zero, duplicate
keys, NaN and infinity are forbidden. Base64url is RFC 4648 URL alphabet,
unpadded and shortest.

The exact signed projection for every message type is the whole canonical typed
payload. The unsigned projection set is empty: packets contain only record IDs
and verifier-derived joins. Typed messages are credential, authorization,
challenge, executor attestation, authority observation, signed tree head,
witness checkpoint, replay transition, revocation snapshot, clock snapshot and
operation result, as closed in the JSON Schema.

## Credentials, time, authorization and runtime

Credentials are leaf-first arrays of one to four typed records. Each issuer key
equals the next subject key; the last record self-links to the policy root pin.
Exactly one path is accepted; alternate parents reject. path_len_remaining
decrements, unknown critical extensions reject, constraints intersect, usage
matches message type, validity is evaluated at a signed clock snapshot, and all
serials must be GOOD in both revocation snapshots.

Timestamps are exactly YYYY-MM-DDTHH:MM:SSZ, with valid Gregorian calendar,
no fraction and no leap second. Ordering uses the signed u64 clock counter.
The verifier owns a persistent rollback floor; local wall time and candidate
time booleans have no authority.

Authorization signs operation, exact repository revision, challenge, nonce,
environment, service and expiry. Challenge signs the same target and a
verifier-issued 32-byte nonce with counter bounds. Attestation signs the full
runtime-manifest record and load-set, argv, environment, mount and network-mode
hashes. All equality joins are byte-exact after canonical decode.

Only PROJECT_OM_LINUX_X86_64_OPENAT2_V1 is supported. Paths are NFC UTF-8
relative POSIX paths: no empty/dot/dot-dot, NUL, backslash, colon, trailing
space/dot or case-fold collision. CON, PRN, AUX, NUL, COM1-COM9 and LPT1-LPT9
reject case-insensitively. Resolution uses a held repository-root fd and openat2
with RESOLVE_BENEATH, RESOLVE_NO_SYMLINKS, RESOLVE_NO_MAGICLINKS,
RESOLVE_NO_XDEV and O_NOFOLLOW. Held descriptors are rechecked for device,
inode, mode, size and bytes; hard-link aliases and identity changes reject.

The runtime manifest exhaustively enumerates executable, interpreter, loader,
transitive shared objects, plugins, configs, argv, cwd, allowlisted environment,
read-only mounts and kernel/profile. Execution uses held fds, empty network
namespace and empty environment before allowlisting. /proc/self/maps and loader
audit output must equal the signed load set before and after; any undeclared or
missing object rejects.

## Replay, proofs, witnesses and revocation

RESERVE, CONSUME and RESTORE receipts sign prior/new hashes and epochs, nonce,
run, target, transaction lineage, quorum index, ack state and tombstone.
new_epoch must equal prior_epoch plus one; hashes chain; RESERVE precedes
CONSUME; two independently pinned quorum receipts commit before acknowledgement.
RESTORE binds reviewer_pinned_epoch and verifier prior-pin record. Its inclusion
and consistency proofs join that same receipt and pin.

Six slots occur exactly C0,R,C1,C2,V0,V1. There are exactly six observation
inclusions, five adjacent consistencies, and two restore proofs (one inclusion,
one reviewer-pin consistency). Inclusion and consistency schemas are disjoint.
RFC6962 uses leaf SHA256(0x00||bytes) and node SHA256(0x01||left||right).
Zero-size inclusion rejects; one-leaf audit path is empty; equal nonzero
consistency requires equal roots and empty path; old size zero requires empty
path and SHA256(empty); old greater than new rejects; index must be below size.
All roots/sizes equal typed signed tree heads and witness tuples.

Policy pins exactly two distinct witness root keys, admin-domain IDs and prior
pin records. Credential paths terminate at assigned roots. Witnesses sign the
same tree tuple, their pin and gossip digest. The verifier compares pins to
persistent state. Missing external administration evidence fails closed;
candidate independence flags do not exist.

V0 is after challenge and before authorization; V1 is after execution and before
acceptance. Each typed snapshot binds the full ordered chain, equally sized
status/proof lists, source/root, evaluation counter and clock. Empty lists,
UNKNOWN/REVOKED, stale root or unequal joins reject.

## Closed bytes, proofs and transport

Each evidentiary byte string occurs once in records with unique ID, kind,
canonical base64url bytes, decimal length and SHA-256. Nested objects refer only
to IDs. Recursive reference enumeration must equal both records and manifest
sets; no orphan, missing, duplicate or undeclared bytes are possible.

The fixed base universe is 51 records: six observations, six tree heads, twelve
witnesses, six observation inclusions, five adjacent consistencies, two restore
proofs, three replay transitions, two revocation snapshots, and one each for
authorization, challenge, attestation, clock, result, runtime manifest, policy,
prior pin and verifier receipt. Exact N equals 51 plus deduplicated credentials,
runtime objects, stdout/stderr chunks and revocation proofs. Declared count,
record length, manifest length, referenced set and recomputed N must match.

Outer packet bytes are not self-hashed. The verifier measures their length/hash
before parsing and writes the result to a verifier-owned receipt and immutable
review-start record, avoiding circular authority.

## Executable matrix

The matrix freezes 19 attacks one-to-one with C75-V2-F001..F019, 15 controls
one-to-one with blockers C75-RPV2-001..015, and four duplicate-key plus four
non-finite parser negatives: 42 cases. Every case embeds exact fixture bytes and
SHA-256, one deterministic mutation, entrypoint and expected first-failure
oracle. Fixtures are TEST_ONLY and never external authentication. This authoring
run specifies executable vectors but executes 0/42 operational cases.

## Review, revalidation and invalidation

Candidate artifacts contain no publication commit. After immutable publication,
a separate review-start record freezes commit, tree, path, blob, runtime and
role. Safety precedes Metrology. REVIEW_PUBLICATION records decision,
supersession and invalidation.

PACKET_REVALIDATION is a separate schema and applies only to byte-identical
packet SHA plus a published review identity. Any change to packet, target, run,
policy, authority or verifier requires a new operational run. Revocation
refresh, clock advance and policy supersession each publish a new review;
failure invalidates prior acceptance. Evidence posture is dynamic for future
real packets, while this artifact retains current non-operational gates.

Falsification: independent Safety finding any alternate interpretation, missing
one-to-one mapping, non-reproducible case or identity drift rejects this
candidate. Operational closure additionally needs an authorized deployed
authority and real verifier-owned executions; none occurred here.
