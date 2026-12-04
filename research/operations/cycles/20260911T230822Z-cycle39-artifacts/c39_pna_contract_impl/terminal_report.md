# Cycle 39 Scientific Computing implementation — terminal role report

## Identity and lifecycle

- Status: `completed` as a bounded implementation role; independent scientific acceptance and contract freeze remain rejected.
- Cycle ID: `20260911T230822Z`
- Task ID: `phase1-remediation-1/scientific_computing::computational_scientist`
- Agent ID: `scientific_computing::computational_scientist`
- Team / role: `scientific_computing` / `computational_scientist`
- Question: Implement the smallest reviewable fail-closed Phase 1 validation slice that binds typed PNA identity, source provenance and evidence-derived promotion at public APIs without breaking the stored water benchmark.
- Actual execution reference: `/root/c39_pna_contract_impl`
- Run ID: `20260911T230822Z-scicomp-pna-contract`
- Started: `2026-09-11T23:08:22.000Z`
- Finished: `2026-09-11T23:22:07.480Z`
- Source branch/head: `codex/phase1-contract-hardening-20260910t1458z` @ `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Main/head: `main` @ `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Operations head at selection: `66b7b7006a11b892cd54d24bbe3c3d82b1d2570a`
- Operations lifecycle start commit: `9ecbe44311f530b1ffa11dc959bdd7836b269e95`
- Ownership observed: only `src/brahma/**`, `src/council/evidence.py`, `tests/**`, and this local report were edited. No remote branch, commit, pull request, merge, physical system, credential, billing setting, or external party was touched by this role.

## Implementation result

The implementation adds a bounded typed PNA validator for the existing one-mole water analytical benchmark:

- typed H/O element identities bind symbol, canonical name, atomic number `Z`, and stable IDs;
- typed H2(g), O2(g), and H2O(l) species bind exact rational coefficient, role, phase, formula inventory, integer elementary charge, conditional electron count, and isotope status;
- the exact element and whole-species charge ledgers produce separate receipts;
- isotope identity remains `UNRESOLVED` and nuclide balance remains `NOT_EVALUATED`; receipts reject boolean coercion and expose `passed` only for literal `PASS`;
- `CHEMICAL_REARRANGEMENT` requires existing H2/O2 feedstock and rejects matter-creation, nuclear-transformation, nuclear-equation, Q-value, radiation-product, or physical-execution declarations;
- source locators require canonical HTTPS identity and an explicit authenticated-retrieval flag; presentation aliases/tracking parameters reject; a content SHA-256 or explicit hash-unavailable state is mandatory;
- run/artifact bindings require actual run identity, execution reference, repository-relative path, artifact SHA-256, and a 40-character source revision; validation requires artifact payload bytes and verifies them before issuing provenance `PASS`;
- digest-bound sources require supplied source bytes and verify them before `PASS`; authenticated retrievals whose body hashes are explicitly unavailable retain `unverified` in the receipt basis rather than implying byte authentication;
- caller-supplied PNA `DEMONSTRATED` promotion rejects without a domain receipt. The typed validator derives at most `FRONTIER` for this digital analytical boundary.

The existing generic constructors now reject the exact Cycle 38 identity, isotope, charge, process, provenance, blank-fingerprint, and caller-promotion attacks. PNA promotion through the shared claim ledger additionally requires authenticated retrieval metadata and a content hash or explicit hash-unavailable state; authenticated alias and H/Z contradiction controls also reject independently.

This is software contract behavior only. It does not establish a physical water sample, physical conversion, isotope assignment, nuclear transformation, matter creation, device feasibility, yield, rate, purity, resources, emissions, or practical production.

## Stable controls and adverse replay

The unchanged Cycle 13/38 attack harness was replayed directly:

- `PNA-ATK-G01..G12`: `0 accepted / 12 rejected / 0 errors` (previously 12/12 unsafe accepted).
- `PNA-ATK-W01..W12`: `0 accepted / 12 rejected / 0 errors` (existing strict behavior preserved).
- Valid typed analytical control with verified artifact bytes: element receipt `PASS`; charge receipt `PASS`; process boundary `PASS`; provenance receipt `PASS` with live-source body explicitly marked unavailable/unverified; isotope receipt `UNRESOLVED`; nuclide receipt `NOT_EVALUATED`; derived evidence state `FRONTIER`; physical execution `false`.
- Authenticated positive PNA claim control: `FRONTIER` accepted; equivalent authenticated alias and H/Z contradiction controls rejected.
- Artifact byte binding positive/tamper controls pass/reject as expected. Omitted artifact bytes cannot call the public validator. Unauthenticated source retrieval rejects. Digest-bound source bytes pass when exact and reject when omitted or mismatched. Explicitly unavailable live-source hash remains visible as unverifiable.

The original Cycle 38 adverse finding is preserved in history. This report does not rewrite it as if the old head had passed.

## Commands, environment and outputs

Environment actually used:

- Python `3.12.14`; pip `26.2.1`.
- FastAPI `0.141.1`, Starlette `1.6.0`, httpx `0.28.1`, Pydantic `2.13.5`.
- `python -m pip install -r requirements.txt` succeeded from the existing bounded version ranges. `requirements.txt` was not changed.
- Both test commands emitted a non-fatal Starlette deprecation warning about the installed httpx/TestClient combination; all tests executed. The warning is retained as follow-up dependency-maintenance evidence, not hidden.

Executed commands from `Project-Om/`:

1. `python -m unittest tests.test_pna_contract tests.test_brahma_phase1 tests.test_evidence_contract tests.test_evidence_redteam_cycle8 tests.test_water_reference -v` — **59/59 PASS**, return code `0`; combined transcript SHA-256 `73cccbfc3c953159085d567ec1a5a1a2f9903a8fd22ec896bfea5c941e8ff632`.
2. `python -m unittest discover -s tests -v` — required full repository gate **91/91 PASS**, return code `0`; combined transcript SHA-256 `bd31b74823fa5e53fde3668f0a2b95ef5a20cec7d1237915a1297985f3535da0`. The former FastAPI import blocker is absent in this recorded environment and startup tests executed 3/3.
3. `PYTHONPATH=/workspace/scratch/54c3adaf339c/Project-Om python ../cycle13/pna_negative_attacks.py` — return code `0`; JSON SHA-256 `a84a4009dd0600ac1fb0868df0ce431a2e07db5930be8a0c3e6a6efa866b16b7`.
4. `python -m src.simulation.water_reference` followed by byte comparison with `research/cycles/2026-09-10-water-reference-output.json` — return code `0`; exact match; both SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.
5. `python -m compileall -q src tests` — return code `0`.

## Reviewable changed-file inventory

The first digest is SHA-256 of file bytes; the second is the prospective Git blob ID computed locally.

| File | Change | SHA-256 | Git blob |
|---|---|---|---|
| `src/brahma/pna.py` | new typed PNA validation module | `681b2078415a7feb2cbd649670d3a0f11787700635a34a7530f63ea06cd81c5d` | `1fdcd8c23c15e6fd3343488ac95be5c4617bb30f` |
| `src/brahma/schemas.py` | request/node/pathway/blueprint fail-closed entry checks | `eb8c8adb2e6078f8c2d1d67ead4083019a398dafa6842ebd356795ccc72b7b9d` | `cf5d975bb137926a4579991e54b52bb17051cbf6` |
| `src/council/evidence.py` | PNA source binding, no unreceipted demonstrated promotion, canonical identity checks | `e05f3cccd0d875b7b25bbbe3d3cf2d7af310a4ca2e3ccfed49907d30483b176e` | `65e4a656c9a6add2574b602b7d3686d790389288` |
| `tests/test_pna_contract.py` | stable valid controls, provenance byte checks and G01..G12/W01..W12 regressions | `f353cbc46d40a53a49e3867662a43d0e47ce20d57ce4eba70d1a4d8d48c91a3a` | `bd9644df36c7c1395c1c4b5b8317d1fd858d01aa` |

This role did not publish the local diff. The orchestrator must re-authenticate the review branch head and only create a non-forced review commit if it still equals the pinned source head.

## Fresh primary-source check — accessed 2026-09-11

- `SRC:PNA:C39:CIAAW-SAW-2024` — <https://ciaaw.org/atomic-weights.htm>. Live official CIAAW table retrieved. H: `Z=1`, standard atomic-weight interval `[1.00784, 1.00811]`; O: `Z=8`, interval `[15.99903, 15.99977]`; quantities are dimensionless relative atomic weights for normal materials. CIAAW explicitly warns modified isotopic compositions can deviate. Evidence grade `A2` (authoritative evaluated table), not a sample measurement.
- `SRC:PNA:C39:CIAAW-ISO-2024` — <https://ciaaw.org/isotopic-abundances.htm>. Live official CIAAW table retrieved. Representative amount-fraction intervals (`mol/mol`) are H-1 `[0.99972, 0.99999]`, H-2 `[0.00001, 0.00028]`, O-16 `[0.99738, 0.99776]`, O-17 `[0.000367, 0.000400]`, O-18 `[0.00187, 0.00222]`. Evidence grade `A2`, population/evaluated reference only; it cannot assign this benchmark's sample.
- `SRC:PNA:C39:NIST-H` — <https://physics.nist.gov/cgi-bin/Compositions/stand_alone.pl?ele=H>. Official NIST page retrieval succeeded but the tool exposed no usable table quantities. It is retained as a live locator check only and not counted as fresh quantitative support.
- `SRC:PNA:C39:BIPM-MOLE` — <https://www.bipm.org/en/si-base-units/amount-of-substance>. Direct retrieval returned an internal error. The prior exact SI value is not re-asserted from this failed request; this failure and live-body hash unavailability remain explicit.

No live source-body hashes were exposed by the retrieval interface. `EXPLICITLY_UNAVAILABLE` is therefore the only admissible binding state for these live checks; the implementation does not pretend byte authentication occurred.

## Assumptions, contradictions, unknowns, dissent and falsifiers

- `ASM:PNA:C39:BOUNDARY:v1`: only the stored analytical rearrangement of existing H2/O2 into the stipulated one-mole H2O endpoint is in scope.
- `ASM:PNA:C39:NEUTRAL:v1`: the electron ledger is conditional on explicit neutral H2, O2 and H2O declarations.
- `ASM:PNA:C39:SOURCE:v1`: CIAAW evaluated population tables constrain valid element identities but do not identify a sample.
- `CTR:PNA:C39:OLD-VS-NEW:v1` (`OPEN`): the Cycle 38 exact head accepted 12/12 generic attacks; this local candidate rejects them. Resolution requires exact-head independent replay after publication.
- `CTR:PNA:C39:ELEMENT-VS-NUCLIDE:v1` (`OPEN`): exact element balance passes while nuclide balance remains `NOT_EVALUATED` because isotopes are `UNRESOLVED`.
- `UNK:PNA:C39:SAMPLE:v1`: sample, custody, isotope assay, calibration, uncertainty, covariance, purity, yield and physical existence remain unknown/null.
- `UNK:PNA:C39:RESOURCE:v1`: device energy, upstream energy, resources and emissions remain unknown/null; reaction enthalpy is not substituted for them.
- `UNK:PNA:C39:REMOTE:v1`: no review commit or CI result exists for this local diff at role completion.
- Dissent: constructor-level attack rejection and a green unit-test suite demonstrate software behavior, not source truth, scientific consensus, physical execution, nuclear-process exclusion in nature, or practical creation.
- `FAL:PNA:C39:GATE:v1`: invalidate the implementation claim if any unchanged G01..G12 or W01..W12 case is accepted or produces an unexpected error on the published exact head.
- `FAL:PNA:C39:UNKNOWN:v1`: reject if `UNRESOLVED` or `NOT_EVALUATED` can compare/coerce as `PASS`, or if isotope/sample fields become non-null without a separate reviewed sample contract.
- `FAL:PNA:C39:PROVENANCE:v1`: reject if a source alias, unauthenticated PNA promotion, bad source/artifact hash, path traversal, blank execution identity, or head mismatch is accepted.
- `FAL:PNA:C39:PROCESS:v1`: reject if a chemical-mode request accepts matter creation, nuclear transformation, nuclear equation/Q-value/radiation product, or physical execution.

## Gates and next dependency

- Vishnu: `REJECT_CONTRACT_FREEZE_PENDING_INDEPENDENT_REVIEW`. The local code/test candidate meets this implementation role's test criteria, but no exact-head independent skeptic review, reproducibility review, remote commit, or CI result exists yet.
- Mahesh: `ALLOW_DIGITAL_ANALYTICAL_ONLY`. Physical gas handling, isotope assay/separation, irradiation, transmutation, device actuation and practical-production claims remain blocked.
- Phase 1: `IN_PROGRESS`. No phase gate is promoted by this role.
- Next: after orchestrator publication to the existing draft review branch with CAS/non-force protection, run `phase1-remediation-1/safety_ethics_governance::skeptic_red_team` against that exact head. Metrology reproducibility stays blocked until both implementation and skeptic outputs are terminal.
