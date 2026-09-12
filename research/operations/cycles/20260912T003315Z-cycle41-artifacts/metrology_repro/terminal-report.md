# Cycle 41 Metrology reproducibility review — terminal report

## Decision

**Vishnu: REJECT. Mahesh: DIGITAL_ONLY. Phase 1: IN_PROGRESS. Contract freeze: REJECT.**

The exact remediation and independent challenge packages are reproducible. That reproducibility confirms both the positive software results and the blocking failure: stored G/W controls reject 24/24 and all tests are green, but the authenticated Cycle 40 challenge receipt reproduces byte-for-byte with **19 unsafe acceptances among 28 novel invalid cases**. Green tests therefore cannot authorize a freeze.

No physical execution, device, sample measurement, isotope assay, nuclide assay, matter creation, nuclear transformation, or external action occurred. The water result is an analytical ledger only. Device/minimum-electricity and upstream-energy values remain `null`; isotope identity remains `UNRESOLVED`; nuclide balance remains `NOT_EVALUATED`.

## Durable identity

| Field | Exact value |
|---|---|
| cycle | `20260912T003315Z` |
| task | `phase1-remediation-1/metrology_verification::reproducibility_reviewer` |
| agent | `metrology_verification::reproducibility_reviewer` |
| team / role | `metrology_verification` / `reproducibility_reviewer` |
| run | `20260912T003315Z-metrology-repro` |
| started | `2026-09-12T00:34:28.858Z` |
| execution reference | `/root/c41_metrology_repro` |
| operations start commit | `76f3a90f948e007a98f6e3a4ed6da06e96b2f834` |
| start-state blob | `fcd7fd30a420ab3bb71f22771c906852a6bf1142` |
| exact code/review head | `8120f04aa128199ebc2d0a2117c15181e81c309d` |
| main | `9a6265a503dcaf2e56298927355859e9e8aa6b9c` |
| prior completed operations head | `7bc659605cd70fe8ed19b716e9b715f59ff220f7` |

The authenticated start-state task at index 107 matches every supplied identity and records status `running` at the supplied start timestamp. PR #1 is open, draft, unmerged, and points to the exact review head.

## Authentication

- GitHub authenticated commit `8120f04...`. All **40/40** runtime code, tests, benchmark fixtures, and golden artifacts used by this review match their Git blobs at that exact head; zero mismatches.
- All 12 PR-changed files are among that authenticated set. The four principal PNA files retain blobs `1fdcd8c2...`, `cf5d975b...`, `65e4a656...`, and `bd9644df...`.
- Cycle 39 terminal report blob `71e2777b...` exists remotely and matches local SHA-256 `077dd782...`.
- Cycle 40 artifact commit `e6e3a486...` is authenticated. All **7/7** package files match remote Git blobs and the package's SHA-256 values; zero mismatches. Terminal report blob is `71aef98f...`; challenge receipt blob is `e5adf385...`.
- Main-source gate documents match all six pinned blobs. The operations summaries are present at prior completed operations head with blobs `2c18a7de...` (Cycle 39) and `3af5c988...` (Cycle 40).

Exact ledgers and comparisons are in `lifecycle-authentication.json`, `exact-head-remote-blobs.tsv`, `exact-head-local-files.tsv`, `exact-head-blob-comparison.log`, `cycle40-remote-blobs.tsv`, `cycle40-local-files.tsv`, and `cycle40-package-comparison.log`.

## Reproduction results

| Package / control | Pass 1 | Pass 2 | Stability |
|---|---:|---:|---|
| Cycle 13/38 stored G01..G12 | 12 reject, 0 accept/error | same | JSON bytes identical, SHA-256 `a84a4009...` |
| Cycle 13/38 stored W01..W12 | 12 reject, 0 accept/error | same | same byte-stable receipt |
| Typed PNA contract tests | 9/9 pass | 9/9 pass | semantic match; transcript duration differs only |
| Water analytical positive control | exact golden match | exact golden match | all three SHA-256 `9eb47087...` |
| Cycle 40 challenge | 55 cases; 36 expected dispositions pass; 19 unsafe accept | same | both runs and stored receipt byte-identical, SHA-256 `6156b40b...` |

Challenge-set breakdown: G `12/12` reject, W `12/12` reject, P `3/3` accept, R `9/28` reject and **19/28 unsafe accept**. Unsafe cases are R01, R02, R03, R06, R07, R09, R10, R11, R12, R13, R14, R15, R20, R22, R24, R25, R26, R27, and R28.

The typed positive control returns element `PASS`, charge `PASS`, process-boundary `PASS`, provenance `PASS` with external source bytes explicitly unverified, derived evidence `FRONTIER`, isotope `UNRESOLVED`, nuclide `NOT_EVALUATED`, and physical execution `false`.

## Tests and CI

| Gate | Command/result | Wall runtime |
|---|---|---:|
| compile | `python -m compileall -q src tests` — exit 0 | 0.036098 s |
| affected targeted | five modules — **59/59 PASS**, no failures/errors | 0.157524 s; unittest 0.085 s |
| full local repository | discovery — **91/91 PASS**, no failures/errors | 0.586412 s; unittest 0.248 s |
| exact-head GitHub CI | run `34657922313`, run 14, job `103454210736` — **91/91 OK** | unittest 0.315 s |

The local full run emitted one nonblocking Starlette/httpx deprecation warning; it did not cause import, discovery, schema, dependency, or test failure. GitHub emitted a nonblocking Node.js action-runtime deprecation warning. An initial reviewer attempt to use absent optional `/usr/bin/time` did not execute tests; it is preserved in `initial-wrapper-failure.log`. Every reported scientific/software run was subsequently executed with exit 0 and nanosecond timing receipts.

## Open contradictions

All seven Cycle 40 contradiction families reproduce unchanged and remain open:

| Stable ID | Reproduced issue | Severity |
|---|---|---:|
| `CTR:C40:LOCATOR-EQUIVALENCE` | query order, default port, and dot-segment equivalent locators receive independent credit | high |
| `CTR:C40:PROVENANCE-SELF-ASSERTION` | invalid hash status, self-authenticated hashless source, and future access date can pass | critical |
| `CTR:C40:REPORT-CONSTRUCTION` | callers can construct privileged physical/demonstrated or isotope/nuclide PASS reports | critical |
| `CTR:C40:MUTABILITY` | validated generic objects can be mutated into forbidden identity/promotion/scope states | critical |
| `CTR:C40:NAMESPACE-BYPASS` | near-PNA namespaces bypass protected identity/scope behavior | critical |
| `CTR:C40:RUN-ARTIFACT-BINDING` | invented but self-consistent run/revision/path and encoded traversal can pass | critical |
| `CTR:C40:SEMANTIC-IDENTITY-SCOPE` | false H/O identity and physical/nuclear semantics can pass at the generic ledger boundary | critical |

Cycle 41 also records `CTR:C41:SOURCE-BODY-BINDING` (fresh external source bytes lack immutable body hashes) and `CTR:C41:SAMPLE-VS-REFERENCE` (reference isotope data exist but sample-linked measurement does not). Falsifiers are explicit in the source ledger and gate matrix.

Dissent: 24/24 stored negative rejection, 3/3 valid acceptance, deterministic water output, 59/59 targeted tests, 91/91 full tests, and green authenticated CI are genuine positive evidence. They do not cover or negate the 19 executed unsafe acceptances, authenticate caller-chosen provenance, or establish scientific/physical truth.

## Fresh source boundary — accessed 2026-09-12

- CIAAW Standard Atomic Weights 2024: H `Z=1`, standard atomic-weight interval `[1.00784, 1.00811]`; O `Z=8`, interval `[15.99903, 15.99977]`. These dimensionless relative atomic weights apply under CIAAW qualifications and do not resolve a particular sample.
- CIAAW Isotopic Compositions 2024: representative amount-fraction intervals (mol/mol) are H-1 `[0.99972, 0.99999]`, H-2 `[0.00001, 0.00028]`, O-16 `[0.99738, 0.99776]`, O-17 `[0.000367, 0.000400]`, and O-18 `[0.00187, 0.00222]`. These remain population references, not sample assays.
- NIST lists isotope-specific relative masses and representative compositions for H-1/H-2/H-3 and O-16/O-17/O-18. That supports keeping sample identity unresolved without measurement.
- W3C PROV-DM models entities, activities, agents, responsibility, derivations, and provenance bundles; provenance-of-provenance supports trust assessment but does not authenticate a caller's assertion.
- RFC 8785 defines deterministic JSON canonicalization useful for repeatable hashing; it does not define source truth, URL equivalence, safe repository paths, execution identity, or semantic validity.

Fresh retrieval succeeded for all six locators. The interface exposed no immutable response-body hashes, so each body hash remains `EXPLICITLY_UNAVAILABLE`. Complete URLs, values, units, assumptions, grades, unknowns, dissent, and falsifiers are in `source-ledger.json`.

## Phase 1 and freeze adjudication

The exact draft review head provides candidate evidence for mechanical stored-benchmark reproducibility, absence of import/schema failures, local full-suite success, and exact-head CI success. Those are not authoritative latest-main completions: PR #1 is draft/unmerged, main remains `9a6265a5...`, and `validation/phase1-status.md` still marks CI, stored benchmark, and no-import/schema latest-main gates unchecked.

The four already checked main gates (schemas, multiscale decomposition, fail-closed feasibility classification, provenance fingerprint implementation) remain recorded as implemented. They are insufficient for contract freeze, and the last two do not imply the stronger boundary properties falsified by Cycle 40/41. The full matrix is in `gate-matrix.json`.

## Next bounded remediation

On a new pinned review head, make privileged validation reports non-forgeable and generic validated objects immutable or revalidated; close PNA-like namespaces and typed semantic identity/scope; canonicalize source locators comprehensively; validate enums and access dates; decode and reject path traversal; anchor run, revision, artifact, and source bodies to trusted immutable registries; and add all R01..R28 cases as regressions. Then rerun independent challenge twice, Metrology reproduction twice, targeted/full local gates, and exact-head CI before considering merge or freeze. Physical or nuclear progression remains out of scope.
