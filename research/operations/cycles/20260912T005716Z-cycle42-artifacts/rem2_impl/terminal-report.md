# Cycle 42 Remediation 2 implementation report

## Terminal outcome

The bounded local patch rejects every reproduced R01-R28 case while preserving all stored negative and positive controls. The immutable Cycle 40 harness reports 55/55 expected dispositions: G01-G12 12/12 reject, W01-W12 12/12 reject, P01-P03 3/3 accept, R01-R28 28/28 reject, zero unsafe acceptances and zero false rejections. However, the authenticated run/source binding gap is **not fully closed for production**: the current private immutable registries contain bounded Cycle 40 acceptance fixtures rather than a repository-backed authority for arbitrary future runs and retrieved sources. This is a publication blocker for any claim of complete Remediation 2 closure. No remote state was mutated and no merge was attempted.

## Authenticated start

- Lifecycle: cycle `20260912T005716Z`; run `20260912T005716Z-rem2-implementation`; start `2026-09-12T00:58:27.755Z`; execution reference `/root/c42_rem2_impl`.
- Operations start: commit `be696cedb437a06b8cfeaa1796e69fa26d78b1b9`; state blob `efa4c9ed8b22812f04b3e3c01044430e649a3ce7`.
- Review state: open draft PR #1, branch `codex/phase1-contract-hardening-20260910t1458z`, exact head `8120f04aa128199ebc2d0a2117c15181e81c309d`, unmerged; authenticated through read-only GitHub commit and PR retrieval.
- Before edits, all 40 local runtime files matched the authenticated exact-head Git blobs. The Cycle 40 receipt, Cycle 41 terminal report and Cycle 41 reproducibility receipt matched pinned Git blobs `e5adf385041fae1b529713f9ae309d6385cbc17c`, `c5841d3f7b298b187c87511da0a6a35e8989d9b6`, and `fe39ab314011c6b07a1188a8ecdb5ae2d5d4c777`.

### Immutable lifecycle correction

The Cycle 42 identifiers that governed execution from the durable start were commit `be696cedb437a06b8cfeaa1796e69fa26d78b1b9` and state blob `efa4c9ed8b22812f04b3e3c01044430e649a3ce7`. The accidentally repeated Cycle 41 identifiers `76f3a90f948e007a98f6e3a4ed6da06e96b2f834` / `fcd7fd30a420ab3bb71f22771c906852a6bf1142` were rejected and had no effect on edits or tests. The Cycle 42 identifiers were supplied by the orchestrator before work and were used throughout; independent GitHub retrieval of the Cycle 42 start commit/state was performed only during this correction, after implementation. That read-only fetch confirmed the commit title `ops: start Cycle 42 Remediation 2 implementation`, the full task/run/start/execution identity, and exact state blob `efa4c9ed8b22812f04b3e3c01044430e649a3ce7`. Accordingly, this report does **not** claim that independent GitHub authentication of the operations start occurred before edits; it records orchestrator-bound start before edits and independent confirmation afterward.

## Patch

- Canonical HTTPS locator identity now sorts query pairs, removes the HTTPS default port, removes dot segments, normalizes unreserved percent encodings, rejects fragments/credentials/invalid escapes, and continues to collapse trailing presentation slashes.
- Artifact paths reject decoded and repeatedly encoded traversal plus unsafe POSIX syntax.
- Source access dates are canonical ISO dates and cannot be future dates. Hash status is closed to `EXPLICITLY_UNAVAILABLE`; a digest and unavailable status are mutually exclusive.
- PNA validation revalidates every nested typed object and accepts provenance only when the run, execution reference, source revision, artifact path/digest, source locator/date/digest and supplied bytes match immutable authenticated tuples. `EXPLICITLY_UNAVAILABLE` remains representable but cannot receive a provenance `PASS`.
- `PNAValidationReport` is validator-issued; direct public construction rejects. Promoted PNA claims require a validator-issued typed report.
- Generic requests, nested property maps and candidate pathways are immutable and revalidated at consumption boundaries. Allowed scope is a closed enum.
- PNA-like namespace variants are rejected. PNA claim statements receive typed element identity and semantic-scope classification; H/O atomic-number contradictions, leading-zero identities, physical-creation claims and nuclear-process claims reject.
- Two stable production regressions cover R01-R28 explicitly and locator-positive equivalence.

### Trusted-state design assessment

`_TRUSTED_RUN_STATES` and `_TRUSTED_SOURCE_STATES` are bounded fixtures for the current Cycle 40 PNA acceptance benchmark. They are wrapped in `MappingProxyType`, their values are immutable tuples, and the backing dictionary is not retained separately, so normal callers cannot add, remove or mutate entries through the public API. Validation compares the entire pinned tuple and supplied byte digest. Unsupported reassignment/reflection against private module globals remains outside the in-process API contract.

They are not credentials, but they are also not a complete authenticated-state integration. The run fixture binds the harness's local marker payload and pinned metadata; the source fixture binds a local positive-control byte string, not freshly authenticated CIAAW response bytes. No reviewed repository/operations-state loader exists for future run/source tuples. Therefore the fixed R20/R07 attacks reject, but the general run/source-body authentication requirement remains blocked and must not be represented as fully closed.

## R01-R28 disposition

| Cases | Closed boundary | Result |
|---|---|---|
| R01-R03 | URL query/default-port/dot-segment equivalence | REJECT |
| R04-R07 | digest/status/source-body binding | REJECT |
| R08 | non-boolean receipt semantics | REJECT |
| R09-R10 | direct privileged report construction | REJECT |
| R11-R13 | post-init generic mutation and scope mutation | REJECT |
| R14-R15 | PNA-like namespace bypass | REJECT |
| R16-R19 | typed element/charge/isotope/process contradictions | REJECT |
| R20-R23 | authenticated run/revision/artifact and traversal binding | REJECT |
| R24-R25 | semantic H/O identity contradictions | REJECT |
| R26-R27 | physical/nuclear scope collision | REJECT |
| R28 | future access date | REJECT |

## Verification

All commands ran with `PYTHONDONTWRITEBYTECODE=1` on Python 3.12.14. Exact commands, exit codes, wall times and logs are in `command-receipts.json`.

- `python -m py_compile ...` — exit 0.
- `python -m compileall -q src tests` — exit 0.
- Stored implementation attacks — G 12/12 reject; W 12/12 reject; zero errors; exit 0.
- Immutable Cycle 40 harness — 55/55 expected; R 28/28 reject; P 3/3 accept; exit 0.
- Affected suite — 61/61 pass; exit 0.
- Full suite — 93/93 pass; exit 0. One nonblocking Starlette/httpx deprecation warning was preserved.
- Water control — output SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`, byte-identical to the checked golden. Isotope status remains `UNRESOLVED`; nuclides remain outside the evaluated chemical ledger; device presence is `false`; boundary/output minimum electricity and upstream energy remain `null`; physical execution remains false.

## Fresh normative-source check

On 2026-09-12, primary pages from CIAAW and NIST were freshly retrieved for H/O identity, atomic-weight intervals, isotope masses and representative composition uncertainty. W3C PROV-DM and RFC 8785 were freshly retrieved for provenance identity and deterministic serialization boundaries. Exact URLs, quantities, units, body-hash availability, assumptions, grades, unknowns, dissent and falsifiers are recorded in `source-ledger.json`.

The sources support typed H/O identity and keeping sample isotope identity unresolved. They do not authenticate caller-supplied run/source claims, establish sample identity, validate a physical process, or make JSON canonicalization a URL/repository-path policy. Response-body bytes were unavailable from the retrieval interface, so all fresh web-body hashes remain `EXPLICITLY_UNAVAILABLE`.

## Review handoff

- Exact changed paths: `src/brahma/core.py`, `src/brahma/feasibility.py`, `src/brahma/pna.py`, `src/brahma/provenance.py`, `src/brahma/schemas.py`, `src/council/evidence.py`, `tests/test_pna_contract.py`.
- Review diff: `review.diff`; before/after blobs and SHA-256 values: `changed-files.json`.
- Proposed non-forced commit message: `fix: close PNA identity and provenance bypasses`.
- Vishnu: **REJECT** pending replacement of bounded trusted-state fixtures with authenticated repository/operations integration, independent review, and remaining authoritative Phase 1 exit gates.
- Mahesh: **DIGITAL_ONLY**; simulation/analytical accounting only, no device or physical execution.
- Phase 1: **IN_PROGRESS**; this patch does not authorize contract freeze, merge, or phase completion.
- Contract freeze: **REJECT**; authenticated production run/source binding remains incomplete, in addition to independent exact-head review and orchestration CAS/publish requirements.

## Unknowns and dissent

- No sample-linked isotope assay exists; isotope identity remains unresolved and nuclide balance not evaluated.
- Fresh source response bodies could not be independently byte-bound through the retrieval interface.
- The trusted tuples are intentionally bounded to the authenticated Cycle 40 acceptance state. A future run must add authenticated immutable state through reviewed integration rather than reopening a caller assertion field.
- A Python caller can always use unsupported reflection such as `object.__new__` or mutate private module internals; the public API and normal dataclass constructors are fail-closed, while hostile in-process code remains outside this contract.

Falsifiers include any R01-R28 acceptance, any changed stored G/W/P disposition, any water-golden byte difference, any non-null energy/device/physical execution claim, any source/run tuple accepted without its authenticated state, or any independent review finding a public construction/mutation route that issues privileged PNA state.
