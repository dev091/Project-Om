# Cycle 312 P1-M01 independent metrology review — PR #253

## Verdict

REJECT / NOT_ACCEPTED

The exact source tree is reconstructable and the committed tests reproduce in two clean,
hash-locked environments. That establishes a useful structural candidate, not an
evidence-backed or institutionally reproducible ledger. Seven of nine independent
metrology cases were consequential false accepts. The implementation itself explicitly
describes source IDs as structural labels only; this review does not reinterpret them as
authenticated source evidence.

## Immutable target and independence

- Repository: dev091/Project-Om
- PR: #253 (draft, open, unmerged at inspection)
- Head: 811f965c216653a35ca936a3f8df4483bd5272bf
- Tree: 8a2b29c1cd37c822078e2f199f5ed4c9886e5d32
- Base: main@2d6fa10ef9f01f1de829e073a5f9ab517f0fd4a6
- Operations provenance at start: de211389c0ca872f4c2a9d7cf2a85607de2affbf
- Runtime identity: /root/cycle312_pr253_metrology
- Review window: 2026-09-23T09:05Z through 2026-09-23T09:15:11Z
- No Safety conclusions were read or shared.
- No source, PR, workflow, operations branch, permission, credential, deployment, or
  external-message mutation was performed.

The repository Git tree was reconstructed from authenticated GitHub blob identities.
Local git write-tree returned the exact expected tree:
8a2b29c1cd37c822078e2f199f5ed4c9886e5d32.

## Reproduction evidence

Two clean CPython 3.12.14 virtual environments were populated offline from the existing
22-wheel cache using pip --require-hashes and requirements-cycle296.lock.

| Gate | Environment A | Environment B |
|---|---:|---:|
| Locked packages | 22/22 | 22/22 |
| Focused ledger tests | 36/36 PASS | 36/36 PASS |
| Full repository suite | 80/80 PASS | 80/80 PASS |
| Hash seed | 1 | 987654 |
| Locale | C.UTF-8 | C |
| Timezone | UTC | Pacific/Honolulu |

The focused and full suites were externally bounded at 120 and 600 seconds. The repository
workflow has a 10-minute job timeout, but no test-command output-byte limit.

## Independent matrix

Result: 9 cases; 2 PASS; 7 false accepts; 0 false rejects.

1. Non-canonical ordering — false accept. Runtime type enforcement accepts a set for
   source_ids; five hash seeds produced five distinct JSON byte serializations.
2. Ordered record JSON roundtrip — pass. An explicitly ordered assumption round-tripped
   through asdict, JSON, and the constructor without semantic drift.
3. Duplicate ID in one ledger — pass. Same-kind duplicate IDs fail closed locally.
4. Cross-ledger ID collision — false accept. ASM:GLOBAL:v1 can name different statements
   in independent ledgers; no repository-backed ID-to-record binding exists.
5. Derived-ID tuple ambiguity — false accept. The unescaped U+001F delimiter lets two
   distinct field tuples derive the same ID.
6. Unresolved source — false accept. A nonexistent but grammatical SRC identity makes
   is_sourced true without source revision, path, bytes, body, or authentication.
7. Resolution without body evidence — false accept. A contradiction becomes RESOLVED
   using only a free-text rationale and nonexistent structural source ID.
8. Evidence-state linkage absent — false accept. A source-free CandidatePathway
   classifies as DEMONSTRATED.
9. Unicode normalization drift — false accept. Canonically equivalent NFC/NFD text
   derives different IDs; no normalization or byte-level identity contract is declared.

These are bounded data-contract findings. They do not claim arbitrary matter creation,
scientific validation, or physical capability.

## CI provenance

- Workflow run: 35822329696
- Job: 107056638333 (core-tests, PASS)
- API head: 811f965c216653a35ca936a3f8df4483bd5272bf
- Actual checkout: synthetic merge 93809ad977c1c98d824d97c3f2d553bead3d9cb0
- Synthetic merge tree: exact candidate tree
  8a2b29c1cd37c822078e2f199f5ed4c9886e5d32
- CI tests: 80/80 PASS
- Jobs/artifacts: 1/0

The green job is informative because its tree equals the candidate tree. It is not a
reproducible run receipt: actions/checkout@v4 and actions/setup-python@v5 are mutable tags,
requirements.txt contains ranges without hashes, checkout persists credentials, and no
environment/source/log artifact was published.

## Acceptance decision and remediation

PR #253 is a useful structural precursor but does not satisfy metrology acceptance.
A separately versioned successor should:

1. define canonical ledger serialization and reject unordered containers;
2. normalize or byte-bind text explicitly, and length-prefix/hash a canonical field
   encoding rather than joining unescaped strings;
3. bind every stable ID globally to an immutable content digest;
4. resolve SRC IDs through repository/operations-backed records containing exact
   revision, path, body bytes, digest, and verification state;
5. keep missing source-body evidence explicitly UNVERIFIED;
6. prevent RESOLVED, REJECTED, or non-speculative pathway states without authenticated
   evidence links;
7. add these seven regressions and publish a hash-locked, SHA-pinned, bounded exact-tree
   execution receipt before independent replay.

Phase 1 remains IN_PROGRESS. This review grants no Vishnu or Mahesh capability.
