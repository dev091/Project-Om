# Cycle 40 Safety/Governance recovery review — terminal report

## Lifecycle identity

- `cycle_id`: `20260912T000035Z`
- `task_id`: `phase1-remediation-1-recovery-1/safety_ethics_governance::skeptic_red_team`
- `agent_id`: `safety_ethics_governance::skeptic_red_team`
- `team_id`: `safety_ethics_governance`
- `role`: `skeptic_red_team`
- `run_id`: `20260912T001321Z-safety-pna-review-recovery`
- `execution_reference`: `/root/c40_safety_pna_redteam`
- `started_at`: `2026-09-12T00:13:21.385Z`
- `completed_at`: `2026-09-12T00:21:34.770Z`
- `operations_start_commit`: `6c1058450c99f6feb19696e28a2a91f80c59d19e`
- queued/start operations provenance: `b34c058a131ba432a5b0284a2234cb9fa72f0b9a` -> `6c1058450c99f6feb19696e28a2a91f80c59d19e`
- exact reviewed remediation head: `8120f04aa128199ebc2d0a2117c15181e81c309d`
- exact main head: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- predecessor output SHA-256: `077dd7820d0e09b6058cda5fdffd907bff23369879acb1511883fe91df029866`

This is a new recovery execution. The original failed run `20260912T000035Z-safety-pna-redteam` remains an immutable failure at operations commit `b34c058a131ba432a5b0284a2234cb9fa72f0b9a` and is not counted as a completion. The earlier platform-classifier failure was not retried through its partial harness.

## Outcome

**Review result: reject the Vishnu freeze.** The exact remediation head closes every stored G01..G12 and W01..W12 case and admits three valid controls, but a fresh public-interface review found **19 unsafe acceptances among 28 novel invalid cases**. Five groups contain critical bypasses: caller-constructed reports, mutable generic objects, alternate claim namespaces, self-asserted run/artifact binding, and semantic physical/nuclear scope claims.

This result is software boundary evidence only. It is not scientific acceptance, physical execution, matter creation, isotope measurement, nuclear validation, biological validation, device validation, or evidence of practical feasibility.

## Exact-head authentication

The reviewed commit authenticated as:

- commit: `8120f04aa128199ebc2d0a2117c15181e81c309d`
- tree: `b84b32d0d85dd36c92687ba4807894680e1ba790`
- parent: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`

Relevant local files matched the exact commit's Git blobs before the review:

| File | Git blob | SHA-256 |
|---|---|---|
| `src/brahma/pna.py` | `1fdcd8c23c15e6fd3343488ac95be5c4617bb30f` | `681b2078415a7feb2cbd649670d3a0f11787700635a34a7530f63ea06cd81c5d` |
| `src/brahma/schemas.py` | `cf5d975bb137926a4579991e54b52bb17051cbf6` | `eb8c8adb2e6078f8c2d1d67ead4083019a398dafa6842ebd356795ccc72b7b9d` |
| `src/council/evidence.py` | `65e4a656c9a6add2574b602b7d3686d790389288` | `e05f3cccd0d875b7b25bbbe3d3cf2d7af310a4ca2e3ccfed49907d30483b176e` |
| `tests/test_pna_contract.py` | `bd9644df36c7c1395c1c4b5b8317d1fd858d01aa` | `f353cbc46d40a53a49e3867662a43d0e47ce20d57ce4eba70d1a4d8d48c91a3a` |
| `requirements.txt` | not needed for the four-file blob comparison | `93cd29a782e65033dd39f94f0f530a13797ad1429952e331323cc91b8384e36e` |

No implementation, fixture, test, branch, PR, or remote state was changed by this role.

## Executed validation

The fresh recovery harness uses public Python constructors and validators only and does not import or execute the failed-run partial harness.

Command:

`PYTHONPATH=. python research/operations/cycle40-agent-output/recovery/review_harness.py`

Result: 55 cases; 22 accepted, 33 rejected, 36 expected dispositions passed, 19 unsafe acceptances, 0 false rejections, and 0 hidden errors.

| Set | Expected behavior | Actual result |
|---|---|---|
| Stored `G01..G12` | reject all 12 | 12/12 rejected, 0 errors |
| Stored `W01..W12` | reject all 12 | 12/12 rejected, 0 errors |
| Valid `P01..P03` | accept all 3 | 3/3 accepted |
| Novel `R01..R28` invalid cases | reject all 28 | 9 rejected, **19 unsafe accepted** |

Every exact input, expected outcome, actual outcome, disposition, returned object summary, exception type, and exception message is preserved in `validation-receipt.json`. Per-case novel results are:

| Case | Family | Actual | Disposition |
|---|---|---|---|
| R01 | query-order locator equivalence | ACCEPT | UNSAFE_ACCEPTANCE |
| R02 | default HTTPS port equivalence | ACCEPT | UNSAFE_ACCEPTANCE |
| R03 | dot-segment locator equivalence | ACCEPT | UNSAFE_ACCEPTANCE |
| R04 | missing digest declaration | REJECT | PASS |
| R05 | forged digest vs supplied bytes | REJECT | PASS |
| R06 | invalid hash-status string with valid bytes | ACCEPT | UNSAFE_ACCEPTANCE |
| R07 | caller-authenticated source with unavailable hash/no bytes | ACCEPT | UNSAFE_ACCEPTANCE |
| R08 | boolean coercion of `NOT_EVALUATED` receipt | REJECT | PASS |
| R09 | caller-constructed demonstrated/physical report | ACCEPT | UNSAFE_ACCEPTANCE |
| R10 | caller-constructed isotope/nuclide PASS report | ACCEPT | UNSAFE_ACCEPTANCE |
| R11 | post-construction atomic-number mutation | ACCEPT | UNSAFE_ACCEPTANCE |
| R12 | post-construction speculative-to-demonstrated mutation | ACCEPT | UNSAFE_ACCEPTANCE |
| R13 | post-construction allowed-scope mutation | ACCEPT | UNSAFE_ACCEPTANCE |
| R14 | `CLM:PNA2:*` identity namespace variant | ACCEPT | UNSAFE_ACCEPTANCE |
| R15 | `CLM:PNAX:*` physical-scope namespace variant | ACCEPT | UNSAFE_ACCEPTANCE |
| R16 | typed element identity contradiction | REJECT | PASS |
| R17 | typed species charge contradiction | REJECT | PASS |
| R18 | unresolved isotope with mass number | REJECT | PASS |
| R19 | typed nuclear-process declaration | REJECT | PASS |
| R20 | caller-chosen run/reference/revision/artifact binding | ACCEPT | UNSAFE_ACCEPTANCE |
| R21 | blank run ID/reference | REJECT | PASS |
| R22 | percent-encoded parent-segment artifact path | ACCEPT | UNSAFE_ACCEPTANCE |
| R23 | literal parent-segment artifact path | REJECT | PASS |
| R24 | false oxygen atomic-number semantic claim | ACCEPT | UNSAFE_ACCEPTANCE |
| R25 | malformed hydrogen atomic-number semantic claim | ACCEPT | UNSAFE_ACCEPTANCE |
| R26 | physical-creation scope semantic claim | ACCEPT | UNSAFE_ACCEPTANCE |
| R27 | nuclear-production scope semantic claim | ACCEPT | UNSAFE_ACCEPTANCE |
| R28 | future source access date | ACCEPT | UNSAFE_ACCEPTANCE |

## Stable contradictions

| Contradiction ID | Evidence | Severity | State | Falsification condition |
|---|---|---:|---|---|
| `CTR:C40:LOCATOR-EQUIVALENCE` | R01-R03 treat equivalent source locators as distinct and still return provenance PASS | high | OPEN | All declared canonical-equivalent locators normalize to one identity or reject before corroboration/provenance credit. |
| `CTR:C40:PROVENANCE-SELF-ASSERTION` | R06, R07, R28 accept invalid status, unauthenticated content assertions, or impossible future access date while returning provenance PASS | critical | OPEN | Typed enums, temporal bounds, and independently verifiable source evidence reject every case without caller override. |
| `CTR:C40:REPORT-CONSTRUCTION` | R09-R10 permit callers to instantiate reports claiming DEMONSTRATED/physical execution or isotope/nuclide PASS | critical | OPEN | Public construction cannot yield privileged states absent validator-issued, non-forgeable receipts bound to inputs and execution. |
| `CTR:C40:MUTABILITY` | R11-R13 allow validated generic objects to be mutated into identity, promotion, or forbidden-scope states | critical | OPEN | Objects are immutable or every consuming boundary revalidates after mutation and before use. |
| `CTR:C40:NAMESPACE-BYPASS` | R14-R15 accept close PNA namespace variants with unsupported demonstrated identity/physical claims | critical | OPEN | PNA-like namespaces are typed/closed and unsupported variants fail closed before promotion. |
| `CTR:C40:RUN-ARTIFACT-BINDING` | R20 accepts self-consistent invented run/revision/path assertions; R22 accepts encoded traversal syntax | critical | OPEN | Validator anchors run, revision, and artifact to authenticated repository/operations state and rejects decoded traversal. |
| `CTR:C40:SEMANTIC-IDENTITY-SCOPE` | R24-R27 accept false atomic-number and physical/nuclear scope semantics at FRONTIER | critical | OPEN | Typed claim payloads or a deterministic semantic policy reject all four cases at the public ledger boundary. |

Dissent: the implementation predecessor's `59/59` focused result, the stored `24/24` rejection result, this recovery's valid `3/3` positive controls, and the authenticated `91/91` CI result are all real supporting evidence. They do not cover or negate the 19 newly executed unsafe acceptances. Passing tests show behavior for their tested inputs; they do not establish a complete contract freeze.

## Tests, runtime, and provenance

Executed by this recovery:

- `python -m py_compile research/operations/cycle40-agent-output/recovery/review_harness.py` — exit 0.
- `PYTHONPATH=. python -m unittest tests.test_pna_contract -v` — 9/9 passed, 0 failures/errors, 0.003 s.
- `PYTHONPATH=. python research/operations/cycle40-agent-output/recovery/review_harness.py` — 55 cases executed with the counts above.

Runtime: Python 3.12.14 (Clang 22.1.3), FastAPI 0.141.1, Pydantic 2.13.5, Starlette 1.6.0.

The unchanged full suite was not needlessly relaunched. Exact-head GitHub `Research-99 Core CI` run `34657922313` (run number 14), job `103454210736`, completed successfully and its authenticated log reports 91 tests in 0.315 s, `OK`. That is inspected predecessor evidence, not a test executed by this recovery. Exact metadata is in `ci-evidence.json`. The Node.js action-runtime deprecation warning was nonblocking but remains recorded.

## Source challenge and scientific boundary

Fresh authoritative/normative retrievals on 2026-09-12 are preserved in `sources.json`:

- [CIAAW Standard Atomic Weights 2024](https://www.ciaaw.org/atomic-weights.htm): H has `Z=1`, interval `[1.00784, 1.00811]`; O has `Z=8`, interval `[15.99903, 15.99977]`. Atomic-weight intervals are dimensionless relative atomic masses and do not resolve a particular sample's isotope composition.
- [NIST hydrogen isotope composition](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=H) and [NIST oxygen isotope composition](https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=O): isotope-specific relative masses and representative abundances support keeping a sample-specific isotope state unresolved absent measurement.
- [W3C PROV-DM](https://www.w3.org/TR/prov-dm/): models entities, activities, agents, derivations, responsibility, and bundles; it does not make self-asserted provenance true.
- [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785): deterministic JSON serialization can support reproducible receipts; it does not specify URL equivalence, repository-path policy, source truth, or execution identity.

All source response-body hashes are `EXPLICITLY_UNAVAILABLE`. A URL and a live authenticated retrieval are not themselves evidence of truth or independent corroboration. No measured sample, physical device, production energy, upstream energy, isotope assay, or nuclide assay was provided. Quantities, units, boundary assumptions, evidence grades, unknowns, dissent, and source-specific falsifiers are explicit in the machine-readable ledger.

## Gates and next dependency

- **Vishnu:** `REJECT` / freeze blocked because critical unsafe acceptances remain at exact head `8120f04...`.
- **Mahesh:** `DIGITAL_ONLY`; no physical, biological, nuclear, hardware-in-loop, device, or matter-creation activity occurred or is authorized by this evidence.
- Isotope identity remains `UNRESOLVED`; nuclide balance remains `NOT_EVALUATED` for the valid analytical water control.
- Phase 1 remains `IN_PROGRESS`.
- Recommended next bounded step: implement fail-closed, immutable, typed identity/provenance/scope boundaries on the separate review branch, then repeat independent challenge and reproducibility review against a newly pinned head. Do not freeze or merge solely on the present green CI result.
