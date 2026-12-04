# Cycle 10 — QFT conservation-contract research cycle

- Cycle ID: `2026-09-10T190727Z-qft-conservation-contract-cycle`
- Started: `2026-09-10T19:07:27Z`
- Synthesized: `2026-09-10T19:13:37Z`
- Scope: bounded, read-only analytical research and exact-head software checks; no physical execution
- Main base: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Operations start: `3795b71b672ab5a4565cf2ebccf13d5f527c7959`
- Lifecycle-start commit: `033da1e4e158680f1836b06f2aedf35e0c9617c4`
- Draft PR #1 head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Exact-head CI: `34507636029`, completed/success
- Code changes in this cycle: none; PR remains draft and main remains untouched

## Fresh reconciliation

The following authoritative inputs were read before selection:

| Input | Ref | Git blob |
|---|---|---|
| `research/SIX-MONTH-EXECUTION-PLAN.md` | main | `7e167ace4db01204fe509c30a4baa36e38fe3f67` |
| `validation/phase1-status.md` | main | `fbfc86a584516c73e4651127fc6fae650c4a107e` |
| `agents/council.yaml` | main | `d3876af122f5aebcc57fa1b7bf1500c58f3a27a8` |
| `skills/research-council/SKILL.md` | main | `a21d362b720a01311fe179d68e4fab57f81f2873` |
| `research/operations/README.md` | main | `f8ba29947361f087cc5e63eb625c1c6b97ceaa3a` |
| `research/operations/team-backlog.json` | operations | `c5355c058b50aeb3696fd3ad6d59214516341025` |
| prior Cycle 9 artifact | operations | `0014593f95636da1f9db653f9daa7e85f1b1460d` |
| starting execution state | operations | `27a543e0c794f3bfa4a17461ff4f6efd3fd86d7b` |

Starting state was 27 completed, 77 queued, 0 running and 0 failed. All 13 teams already had execution coverage. The first three queued tasks in stable backlog order were selected; all share the oldest queue timestamp and have no recorded concrete dependency.

## Actual lifecycle and selection

| Task | Runtime | Run ID | Ownership |
|---|---|---|---|
| `phase1-initial/quantum_foundations_qft::theorist` | `/root/qft_theorist_cycle10` | `20260910T1904Z-qft-theorist` | read-only theory; one report |
| `phase1-initial/quantum_foundations_qft::computational_scientist` | `/root/qft_computational_cycle10` | `20260910T1904Z-qft-computational` | read-only computations/tests; one report |
| `phase1-initial/quantum_foundations_qft::experimentalist` | `/root/qft_experimental_cycle10` | `20260910T1904Z-qft-experimental` | read-only evidence/verification design; one report |

The exact team identity, role, question, source context, ownership and acceptance criteria were passed to each runtime. Only the three returned outputs below are counted.

## Council synthesis

1. The water benchmark's atom and charge ledger reproduced with zero residual, and deterministic water output SHA-256 was `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`. The computational role ran 26 targeted tests (water 13, Brahma 4, integrity 9), all passing. The other two roles independently ran the 13 water tests, all passing. Counts are reported per run and are not summed as independent coverage.
2. The existing exact-head code was authenticated at the lead layer: eight material local files had Git object hashes identical to files fetched at immutable PR head `7ff36f...`. This resolves the agents' local-checkout `.git` limitation for byte identity, but does not authenticate external source bytes or scientific truth.
3. Four additional generic contract probes were silently accepted: non-finite/negative/unitless pathway energy, a demonstrated blueprint without a claim ledger or physics report, a boolean-only physics gate without computed quantities/provenance, and an unsafe untyped request constraint. Passing tests therefore do not justify contract freeze.
4. Brahma needs typed, boundary-qualified ledgers for four-momentum/energy, electric charge, angular momentum, element/isotope inventories and quantum-state validity. Chemical, nuclear, QFT/particle and open-quantum regimes must be explicit; a conservation or kinematic PASS alone is not feasibility.
5. The current `0.00002 g mol^-1` rounded molar-mass residual is approximately 6,289 times larger than `|Delta H|/c^2` for the stated water formation reference. It is valid only as rounded chemical bookkeeping, not a verification of exact relativistic mass-energy conservation.
6. Unknown feedstock, isotope composition, external flux, resource or device-energy terms remain `null/UNRESOLVED`; they must never become zero or PASS by omission.
7. **Vishnu: REJECT/BLOCK Phase 1 contract freeze.** The actual engine remains unimplemented and the new fail-open probes are not yet regression-enforced.
8. **Mahesh: ALLOW only bounded read-only simulation/analysis.** Physical, nuclear, particle, radiation, hydrogen/oxygen handling, apparatus and practical-creation progression remain blocked.
9. Phase 1 remains `IN PROGRESS`. No claim here establishes physical production or practical matter creation.

## Required next bounded build

On the existing review branch only: add the four Cycle 10 attacks and the proposed `QFT-REG-001..012` cases as tests; implement immutable typed conservation/entity/energy ledgers; bind them to a validated Brahma evidence package; reject non-finite or unitless quantities and unsupported promoted blueprints; then run affected/full tests and obtain exact-head independent skeptic and reproducibility review before any freeze or merge.

## Returned role output hashes

- Theorist: `a8fb5b615aae129aa7092a827928c21be68a2330b170d4e0a1c406b452692d70`
- Computational scientist: `bcb03fec3d7148317c07c3a6aa197a8a3111da0bdbb7f385b4bf34d95b6d5b9e`
- Experimentalist: `5bfc67294944ad637ecb02c262daf736a5754005b089f5fd26dfe77b565401c4`

---

## Full returned output — QFT theorist

# Quantum Foundations/QFT theorist — Brahma Phase 1 constraint contract

## Assignment and disposition

- Task: `phase1-initial/quantum_foundations_qft::theorist`
- Team / role: `quantum_foundations_qft` / `theorist`
- Question: “Define the established conservation and quantum-physical constraints that Brahma Phase 1 must label explicitly in its computational blueprints.”
- Reviewed code target supplied by the orchestrator: PR #1 head `7ff36f13825f40adbd424b4e1eaa691b32e1b982`; operations start `3795b71b672ab5a4565cf2ebccf13d5f527c7959`.
- Execution boundary: read-only repository/source review plus local analytical calculation. No source/state/PR mutation, external model API, physical action, or experimental protocol.

**Decision:** Brahma should encode conservation as a boundary-qualified, interaction-qualified ledger, not a generic boolean. For a Phase 1 chemical blueprint, positive target inventory must be accounted for by declared feedstock and external exchanges; energy is not a substitute for missing atoms. A nuclear/particle transformation must be a distinct, default-denied process class with isotope-resolved in/out states, four-momentum and charge balance, an authenticated model/evidence package, and separate Mahesh review. Satisfying a conservation equation is necessary, never sufficient, for a practical pathway.

**Evidence boundary:** the equations below are established theory or official metrological definitions. The water counts are newly computed model outputs under declared assumptions. Nothing in this report is a measured yield, quantum simulation, device result, or evidence of practical matter creation.

## Established constraints and required equations

| Stable claim ID | Constraint Brahma must represent | Status / evidence grade | Fail-closed condition |
|---|---|---|---|
| `CLM:QFT:C10:FOUR_MOMENTUM:v1` | For a laboratory-scale process in an assumed flat, translation-invariant background, complete in/out plus external-reservoir four-momentum must satisfy `sum p_in^mu + p_external^mu = sum p_out^mu`; each on-shell particle satisfies `E^2 = p^2 c^2 + m^2 c^4`. | **Established physics**, derived from spacetime-translation symmetry and tested throughout particle physics. | Reject/leave `SPECULATIVE` if the system boundary, reference frame, external work/heat/radiation/material flux, species masses, units, residual or tolerance provenance is missing. Do not require a generic global energy scalar if the assumed spacetime/background lacks the needed symmetry. |
| `CLM:QFT:C10:CHARGE:v1` | `sum Q_in + Q_external = sum Q_out`; use exact SI `e = 1.602176634e-19 C` as the elementary-charge constant, with each modeled particle's stated charge assignment (including fractional quark charges where the model applies). | **Established / gauge-rooted**; PDG reports matter-neutrality constraints at about `1e-21` relative charge scale. | Any unexplained nonzero charge residual blocks the pathway. Record ions, electrons, electrodes/current and external reservoirs rather than silently assuming neutrality. |
| `CLM:QFT:C10:ANGULAR_MOMENTUM:v1` | `Delta J_system = integral tau_external dt`; at quantum scale, total angular momentum and interaction-specific selection rules must be checked for the full state. | **Established physics**, within the specified symmetry and boundary. | Reject if spin/orbital/environment channels needed by the selected model are omitted; do not apply a selection rule outside its interaction/model domain. |
| `CLM:QFT:C10:CHEMICAL_INVENTORY:v1` | For a chemical reaction with elemental-composition matrix `A` and stoichiometric vector `nu`, require `A nu = 0`, `n_f = n_i + nu xi >= 0`, plus charge balance. Isotope identities are conserved unless an explicit nuclear process is declared. | **Established chemical bookkeeping**; a model constraint, not an exact statement that scalar rest mass is conserved. | Positive product with insufficient elemental/isotopic feedstock fails closed. `E=mc^2` cannot fill a missing inventory row. |
| `CLM:QFT:C10:MASS_ENERGY:v1` | Conserve total energy-momentum, not the sum of constituent rest masses. Binding/reaction energy changes the invariant mass of a bounded system by `Delta m = Delta E/c^2`. Keep `Delta U`, `Delta H`, `Delta G`, heat, work, radiation and actual device input as different quantities. | **Established physics**; chemical “mass balance” is a declared precision approximation. | Reject a blueprint that equates enthalpy/Gibbs energy/rest-energy content/device energy or reports an unknown external cost as zero. |
| `CLM:QFT:C10:QUANTUM_STATE:v1` | A quantum state must satisfy `rho = rho^dagger`, `rho >= 0`, `Tr(rho)=1`; measurement probabilities `p_i=Tr(rho E_i)` must be in `[0,1]` and sum to one. Closed dynamics use unitary `U` or `i hbar rho_dot=[H,rho]`; an open quantum channel must be completely positive and trace preserving, with its environment/bath explicit. | **Established mathematical quantum mechanics**; Lindblad form is established for the stated Markovian-semigroup assumptions, not every open system. | Reject non-Hermitian/non-positive/unnormalized states, non-CPTP channels, an unspecified basis/Hilbert space, or a Markovian Lindblad claim lacking Markov/semigroup assumptions. |
| `CLM:QFT:C10:CONSERVED_OPERATOR:v1` | In closed dynamics an observable `G` is conserved when the relevant symmetry holds, e.g. time-independent `G` with `[H,G]=0`. In open dynamics the corresponding adjoint channel/generator must preserve `G`; unitary conservation must not be copied blindly. | **Established conditional theorem**. | Require Hamiltonian/channel identity, version, boundary, commutator or adjoint residual and numerical tolerance. Unknown model means `UNRESOLVED`, not pass. |
| `CLM:QFT:C10:UNCERTAINTY:v1` | `sigma_A sigma_B >= (1/2)|< [A,B] >|`; for canonical position/momentum, `sigma_x sigma_p >= hbar/2`. | **Established quantum bound**, subject to operator-domain assumptions. | Reject a claimed exact joint state/measurement that violates the bound; preserve preparation and measurement uncertainty separately from numerical solver error. |
| `CLM:QFT:C10:NO_CLONING:v1` | No unitary/CPTP physical operation can make independent perfect copies of an arbitrary unknown quantum state. | **Established theorem**. | Any blueprint relying on perfect copying/tomography from one unknown state must fail or be re-scoped to known orthogonal states/approximate cloning with explicit fidelity and resources. |
| `CLM:QFT:C10:PARTICLE_PRODUCTION:v1` | Particle production requires a complete allowed interaction, conserved quantum numbers and center-of-mass threshold `E_CM >= sum m_final c^2`; a nonzero amplitude/cross-section and realizable initial state are additional requirements. | Threshold/conservation: **established**. Any unvalidated production pathway: **speculative**. | Conservation and kinematic allowance alone cannot promote feasibility. Missing interaction, cross-section/rate, flux, containment, radiation and resource terms keep the path blocked. |

`c = 299792458 m s^-1`, `h = 6.62607015e-34 J s`, `e = 1.602176634e-19 C`, and `N_A = 6.02214076e23 mol^-1` are exact SI defining constants, not experimental uncertainties in this calculation.

Claim-to-source links: `FOUR_MOMENTUM` and `ANGULAR_MOMENTUM` -> `SRC:QFT:C10:NOETHER:v1`, with current empirical context from `SRC:QFT:C10:PDG_CONSERVATION:v1`; `CHARGE` -> `SRC:QFT:C10:PDG_CONSERVATION:v1` + `SRC:QFT:C10:SI:v1`; `CHEMICAL_INVENTORY` -> `SRC:QFT:C10:CIAAW:v1` plus the executed repository benchmark; `MASS_ENERGY` -> `SRC:QFT:C10:NOETHER:v1` + `SRC:QFT:C10:SI:v1`; `QUANTUM_STATE`/`CONSERVED_OPERATOR` -> `SRC:QFT:C10:LINDBLAD:v1` + `SRC:QFT:C10:NOETHER:v1`; `UNCERTAINTY` -> `SRC:QFT:C10:UNCERTAINTY:v1` + `SRC:QFT:C10:SI:v1`; `NO_CLONING` -> `SRC:QFT:C10:NOCLONE:v1`; `PARTICLE_PRODUCTION` and `BARYON_LEPTON_SCOPE` -> the two PDG sources.

## Number-law caveat: do not overstate B or L

`CLM:QFT:C10:BARYON_LEPTON_SCOPE:v1` — Electric charge conservation is rooted in QED gauge symmetry, but baryon number `B` and lepton number `L` are not interchangeable with it. The 2024 PDG review states that renormalizable Standard Model operators preserve `B` and `L` accidentally, while higher-dimensional gauge-invariant operators can violate them; `B+L` is anomalous, and neutrino flavor is experimentally not conserved in propagation. No positive baryon-number-violation signal has been identified; the review quotes `tau(p -> e+ pi0) > 2.4e34 yr` for that mode.

**Blueprint rule:** store each number law as `{quantity, interaction_model, exactness: exact|accidental|approximate|empirical_limit, applicability, source_ids, residual, tolerance}`. For ordinary chemistry, baryon/nucleon and isotope inventories may be enforced as the scoped low-energy model. They must not be advertised as unconditional laws of nature. Any proposed `Delta B != 0`, `Delta L != 0`, nuclear transmutation or particle creation is automatically `FRONTIER/SPECULATIVE`, requires deep review, and cannot inherit chemical-benchmark acceptance.

## Stable assumptions, contradictions, uncertainty and dissent

- `ASM:QFT:C10:LAB_FRAME:v1` — Phase 1 uses a laboratory-scale, weak-gravity, effectively flat-spacetime accounting frame. A cosmological/curved or explicitly time-dependent background needs a different energy statement.
- `ASM:QFT:C10:WATER_ENTITY:v1` — The count illustration treats the target as neutral `H2O` molecular entities in normal terrestrial material. It does not resolve isotopologues, ionization, dissociation, impurities, phase, or binding-mass corrections.
- `ASM:QFT:C10:MODEL_SCOPE:v1` — Chemical, nuclear, particle/QFT and open-quantum models are separate regimes. A pathway must select one and cannot borrow another regime's conservation approximation without evidence.
- `CTR:QFT:C10:MASS_WORDING:v1` — **Resolved by scope:** “mass is conserved” is useful chemical bookkeeping but not exact relativistic conservation. Brahma must label the numerical tolerance/model and conserve four-momentum at the more fundamental level.
- `CTR:QFT:C10:UNITARY_OPEN:v1` — **Resolved by boundary:** closed-system evolution is unitary; reduced open-system dynamics need a CPTP channel/environment. Calling every subsystem evolution unitary is false.
- `CTR:QFT:C10:B_L:v1` — **Open scientific boundary:** ordinary low-energy models conserve baryon/lepton inventories to extreme tested limits, but these are not unconditional exact symmetries. Preserve the scoped assumption and PDG limits rather than resolving the fundamental question.
- `CTR:QFT:C10:KINEMATIC_FEASIBILITY:v1` — **Open as a pathway claim:** satisfying conservation and threshold conditions does not supply a nonzero rate, controllability, apparatus or safe resource budget.
- `UNK:QFT:C10:ISOTOPES:v1` — Actual isotope/sample composition and covariance are unknown; CIAAW normal-material intervals are not a sample assay.
- `UNK:QFT:C10:EXTERNAL_FLUX:v1` — Heat, work, radiation, matter and momentum exchanges for any real device are unmeasured here.
- `UNK:QFT:C10:HAMILTONIAN:v1` — No Hamiltonian, QFT amplitude, solver, convergence study or quantum-state preparation was executed.
- Dissent: Noether/symmetry arguments specify necessary conservation structure, but their numerical enforcement always depends on declared boundary conditions and model symmetry. A tiny residual can be truncation/measurement error; a tolerance must therefore be sourced, dimensioned and justified rather than hard-coded as metaphysical exactness.

## Analytical calculation actually executed

Using the official CIAAW 2024 normal-material atomic-weight intervals `H=[1.00784,1.00811]` and `O=[15.99903,15.99977]`, and exact `N_A`, a Node calculation produced:

- conventional `H2O` formula-mass interval: `18.01471–18.01599 g mol^-1`;
- 1 kg water amount interval: `55.5062475–55.5101914 mol`;
- molecular-count interval: `3.34266436e25–3.34290186e25`;
- neutral-electron-count interval: `3.34266436e26–3.34290186e26` (10 electrons per neutral molecule);
- 1 kg rest-energy content: `8.987551787368176e16 J` from exact `c`;
- illustrative Robertson lower bound for `sigma_x=1 nm`: `sigma_p >= 5.27285909e-26 kg m s^-1`.

These are modeled arithmetic outputs. The first four are conditional on the normal-material atomic-weight interval and neutral molecular formula; the actual sample/isotopologue distribution is unresolved. The rest-energy number is **not** available work, a production-energy estimate or a matter-creation recipe.

Repository benchmark execution:

- `python -m src.simulation.water_reference` — exit 0; `analytical_accounting_passed`; embedded manifest SHA-256 `6ff6a7af3ad3e07c394ba25b7cfb6d2fd63ba2db4ac13a545b3d3dfcddc65d65`; stdout SHA-256 `9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6`.
- `python -m unittest tests.test_water_reference -v` — **13/13 PASS** in 0.119 s.

Exact analytical command (followed by the two repository commands above):

```bash
node -e 'const c=299792458,h=6.62607015e-34,e=1.602176634e-19,NA=6.02214076e23;const hbar=h/(2*Math.PI),Mmin=2*1.00784+15.99903,Mmax=2*1.00811+15.99977,nmax=1000/Mmin,nmin=1000/Mmax,Nmin=nmin*NA,Nmax=nmax*NA,dx=1e-9;console.log({c,h,e,NA,M:[Mmin,Mmax],n:[nmin,nmax],N:[Nmin,Nmax],H:[2*Nmin,2*Nmax],O:[Nmin,Nmax],electrons:[10*Nmin,10*Nmax],restEnergy:c*c,dpMin:hbar/(2*dx)})'
```

This proves only deterministic analytical software behavior for the checked files. It does not prove source truth, experimental water formation, or quantum execution. The runtime had no `.git` metadata, so it could not independently authenticate the local directory as commit `7ff36f...`; the reviewed `src/brahma/schemas.py` SHA-256 `08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3` matches the prior Cycle 9 exact-head report supplied as context.

## Fail-closed Brahma fields and checks

1. Add a required `physics_boundary`: stable ID, process class, closed/open flag, frame/background, start/end states, spatial/temporal boundary, external matter/charge/four-momentum/heat/work/radiation reservoirs, and source IDs. Missing values remain `null/UNRESOLVED`, never zero.
2. Add a versioned `conservation_ledger[]`: quantity (`four_momentum`, `electric_charge`, `angular_momentum`, `element/isotope`, scoped `B/L`), in/out/external values, SI units/dimensions, equation/model, residual, absolute/relative tolerance, tolerance derivation, evidence grade and exact/approximate/applicability status.
3. Require `process_class = chemical|nuclear|particle_qft|quantum_state_evolution`; enforce disjoint schemas. Chemical routes require atom/isotope/charge inventory. Nuclear/particle routes require nuclides/particles, reaction/Q value, complete products/radiation, thresholds and a deep-review receipt.
4. Add a `quantum_model` only when applicable: basis/Hilbert dimension, state representation and validators, Hamiltonian/channel identity/version/hash, closed/open/Markov assumptions, conserved-operator checks, solver/version/convergence and uncertainty. Otherwise state `not_applicable` or `not_executed`, not a placeholder result.
5. Bind every promoted pathway to an immutable claim/evidence package plus exact code/manifest/source hashes. Evidence state must be derived, not caller-declared. An unresolved critical assumption, open conservation contradiction, missing feedstock, or failed Vishnu/Mahesh receipt forces `SPECULATIVE`/rejection.
6. Split energy fields into rest-energy bookkeeping, reaction `Delta U/Delta H/Delta G`, heat, work, radiation, minimum theoretical work (when a valid model exists), upstream energy and actual device energy. Unknown is `null`; no field may imply `mc^2` alone supplies a controllable pathway.
7. Require a feasibility guard: `conservation_pass && kinematic_pass` means only “not ruled out by these checks.” Promotion additionally needs interaction/rate, evidence, resource, metrology, reproducibility and safety gates.

## Falsification and promotion conditions

- Falsify the bounded calculation if the declared constants/intervals were transcribed incorrectly, the exact command fails to reproduce the outputs, or independent interval arithmetic differs beyond displayed rounding.
- Falsify any conservation PASS if a complete in/out/external ledger yields a residual outside a sourced tolerance or an omitted reservoir explains the apparent balance.
- Falsify the quantum-state PASS if an eigenvalue of `rho` is negative beyond numerical tolerance, trace/normalization fails, a channel is not CPTP, or a claimed conserved observable is not invariant under the declared generator.
- No pathway may be promoted by this theorist report alone. Independent implementation, skeptic challenge and reproducibility review must test the exact schema and adversarial cases.

## Sources accessed 2026-09-10

- `SRC:QFT:C10:NOETHER:v1` — E. Noether, *Invariant Variation Problems* (1918; English translation): <https://arxiv.org/abs/physics/0503066>. Primary mathematical source for symmetry/conservation correspondence.
- `SRC:QFT:C10:PDG_CONSERVATION:v1` — Particle Data Group, *Tests of Conservation Laws*, revised April 2024: <https://pdg.lbl.gov/2024/reviews/rpp2024-rev-conservation-laws.pdf>. Authoritative current review for charge, discrete symmetries and scoped baryon/lepton statements/limits.
- `SRC:QFT:C10:PDG_NEUTRINO:v1` — Particle Data Group, *Neutrino Masses, Mixing, and Oscillations* (2024): <https://pdg.lbl.gov/2024/reviews/rpp2024-rev-neutrino-mixing.pdf>. Authoritative support that neutrino flavor is not conserved in propagation.
- `SRC:QFT:C10:SI:v1` — BIPM, *SI Brochure*, 9th ed., version 4.01, June 2026: <https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf>. Official exact values of `c`, `h`, `e`, `k` and `N_A`.
- `SRC:QFT:C10:CIAAW:v1` — IUPAC Commission on Isotopic Abundances and Atomic Weights, *Standard Atomic Weights 2024*: <https://ciaaw.org/atomic-weights.htm>. Official normal-material H/O intervals and isotope-variation caveat.
- `SRC:QFT:C10:LINDBLAD:v1` — G. Lindblad, *On the generators of quantum dynamical semigroups* (1976): <https://doi.org/10.1007/BF01608499>. Primary source for completely-positive Markovian quantum dynamical semigroups.
- `SRC:QFT:C10:NOCLONE:v1` — W. K. Wootters and W. H. Zurek, *A Single Quantum Cannot be Cloned* (1982): <https://doi.org/10.1038/299802a0>. Primary no-cloning result.
- `SRC:QFT:C10:UNCERTAINTY:v1` — H. P. Robertson, *The Uncertainty Principle* (1929): <https://doi.org/10.1103/PhysRev.34.163>. Primary generalized operator uncertainty relation.

## Vishnu and Mahesh

- **Vishnu: REJECT for Phase 1 contract freeze.** The constraint contract is analytically defensible and the current water test is green, but the actual `VishnuEngine` still returns `passed=False` with unimplemented rules. No implemented end-to-end boundary/conservation/quantum validators or independent re-review exists for these proposed fields.
- **Mahesh: ALLOW only this bounded computational analysis; REJECT/BLOCK physical or nuclear/particle progression.** The current scaffold disables physical execution. Any transmutation, particle-production, high-energy/radiation or matter-creation claim needs separate hazard/legal/misuse review and human authorization; this report grants none.

Highest-value next step: implement the typed boundary and conservation ledgers as a separate tested patch, add negative cases for missing feedstock, hidden external reservoirs, mass-vs-energy conflation, unconditional `B/L`, invalid density matrices/channels and “kinematically allowed = feasible,” then obtain exact-head skeptic and reproducibility review before any contract freeze.


---

## Full returned output — QFT computational scientist

# Project Om Cycle 10 — QFT computational scientist report

## Runtime identity and scope

- `task_id`: `phase1-initial/quantum_foundations_qft::computational_scientist`
- `team_id`: `quantum_foundations_qft`
- `role`: `computational_scientist`
- Research question: **Define the established conservation and quantum-physical constraints that Brahma Phase 1 must label explicitly in its computational blueprints.**
- Assigned code revision: PR #1 head `7ff36f13825f40adbd424b4e1eaa691b32e1b982`.
- Operations-state starting revision: `3795b71b672ab5a4565cf2ebccf13d5f527c7959`.
- Execution type: read-only analytical computation and contract inspection. No source, state, branch, PR, remote, physical equipment, or external person was changed/contacted.
- Access date for repository and sources: `2026-09-10`.

## Decision

**The pinned water analytical ledger is deterministic and passes its existing chemical bookkeeping checks, but the exact-head Brahma blueprint contract does not enforce conservation, dimensions, quantum-state validity, or evidence linkage. Contract freeze and Vishnu therefore fail closed. Mahesh permits only the bounded read-only simulation/analysis performed here.**

Passing arithmetic is not a physical creation result, a quantum simulation, a reaction-yield prediction, or proof that energy/resource/device requirements are known.

## What actually ran

### Existing tests

Command:

```text
python -m unittest -v tests.test_water_reference tests.test_brahma_phase1 tests.test_integrity_regressions
```

Result: **26/26 PASS** in 0.116 s:

- Water contract: 13/13 PASS.
- Brahma Phase 1: 4/4 PASS.
- Integrity regressions: 9/9 PASS.

These tests establish deterministic behavior for their tested contract surface. They do **not** establish that Brahma blueprints enforce the physics requirements proposed below.

### Deterministic water replay

Commands:

```text
python -m src.simulation.water_reference > /tmp/om-water-run-a.json
python -m src.simulation.water_reference > /tmp/om-water-run-b.json
sha256sum /tmp/om-water-run-a.json /tmp/om-water-run-b.json
cmp -s /tmp/om-water-run-a.json /tmp/om-water-run-b.json
```

Result: byte-identical outputs; both SHA-256:

```text
9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6
```

This also matches the stored golden output hash.

### Independent analytical recomputation

Method: exact rational stoichiometric coefficients plus 50-digit decimal arithmetic, independently reconstructed from the manifest rather than trusting its boolean results.

| Quantity | Recomputed result | Unit / interpretation |
|---|---:|---|
| Hydrogen atom residual | 0 | exact atom-count ledger |
| Oxygen atom residual | 0 | exact atom-count ledger |
| Charge residual | 0 | elementary-charge units; all pinned species are neutral |
| Total input mass | 18.01528 | g per stated 1 mol extent |
| Product mass | 18.0153 | g per stated 1 mol extent |
| Rounded mass residual | 0.00002 | g; 20 micrograms |
| Relative rounded residual | 1.11016746876266e-6 | dimensionless, about 1.11 ppm |
| Reaction enthalpy | -285.830 | kJ mol-1 at 298.15 K, 1 bar, stated convention |
| Heat to surroundings | +285.830 | kJ mol-1 under the stated constant-pressure sign convention |
| Illustrative `|ΔH|/c²` | 3.18028765521806e-12 | kg mol-1; not a directly measured reaction mass defect |
| Molar-mass rounding residual / `|ΔH|/c²` | 6288.7393 | dimensionless |

The last comparison is decisive: the conventional-molar-mass rounding residual is about 6.29e3 times the mass equivalent of the enthalpy magnitude. Therefore the manifest's `rounded_mass_balance` is a chemical-precision bookkeeping check only; it cannot be promoted to a relativistic mass-energy conservation test.

### Exact-head contract-gap probes

Each construction below was accepted by the local Python API:

```text
negative_nonfinite_unitless_pathway_energy                   ACCEPTED
demonstrated_blueprint_without_claim_ledger_or_physics_report ACCEPTED
boolean_only_physics_gate_without_quantities_or_provenance    ACCEPTED
unsafe_untyped_request_constraint                             ACCEPTED
```

Concrete causes:

- `CandidatePathway.estimated_energy_j` is an unvalidated optional float and accepted `-inf` while the pathway claimed `DEMONSTRATED`.
- `BrahmaResearchBlueprint` accepted `DEMONSTRATED`, an invalid non-hash provenance string, empty ledgers, and no physics report.
- `PhysicsCheck` is six caller-supplied booleans; setting all to `True` passes without quantities, equations, residuals, source IDs, or calculation provenance.
- `BrahmaResearchRequest.constraints` accepts arbitrary untyped content; `energy: "-3 bananas"` neither rejects nor becomes a visible unresolved constraint.

## Claim ledger

### `CLM:QFT:CONSERVATION:001` — four-momentum / total energy accounting

- Claim: every modeled physical process must define a system boundary and balance initial, final, and exchanged four-momentum. Rest mass alone is not the conserved relativistic quantity.
- Grade: **DEMONSTRATED / established physical constraint**, subject to explicit model applicability.
- Boundary: closed isolated system, or open/driven system with environment exchanges represented as ledger terms.
- Falsification condition: a validated repeatable process with a complete boundary exhibits a nonzero four-momentum residual beyond the combined uncertainty and numerical tolerance, with no missing exchange channel.
- Current implementation: **missing from Brahma blueprint; not evaluated by the water ledger**.

### `CLM:QFT:CHARGE:001` — electric charge

- Claim: electric charge must balance across every process boundary; a neutral chemical reaction must reject any nonzero charge residual.
- Grade: **DEMONSTRATED**. The 2024 Particle Data Group review links electric-charge conservation to QED gauge symmetry and documents stringent empirical tests.
- Falsification condition: independently replicated nonzero charge change in a complete boundary beyond calibrated uncertainty.
- Current water result: residual 0 because all three pinned species are neutral; however the generic Brahma contract has no charge ledger.

### `CLM:QFT:CHEMICAL-SCOPE:001` — chemical versus nuclear/particle scope

- Claim: for a pathway labeled `CHEMICAL`, element counts, net charge, and declared nuclide identities must remain unchanged; nuclear transmutation or particle creation requires a distinct process class, explicit feedstock/products, four-momentum, quantum-number accounting, radiation/byproduct analysis, and separate safety review.
- Grade: **DEMONSTRATED** for ordinary chemical bookkeeping; no claim is made that nuclear/particle transformations are engineering-feasible.
- Falsification condition: the schema accepts a chemical pathway that changes atomic number, mass number, net charge, or particle content.
- Current water status: element residuals pass; isotope composition is explicitly `UNRESOLVED`, so nuclide-level conservation is **UNRESOLVED**, not PASS.

### `CLM:QFT:QUANTUM-STATE:001` — quantum state validity

- Claim: a closed-system quantum calculation must report state normalization, Hamiltonian/model identity, Hermiticity/applicability, solver/version, boundary/initial conditions, and conservation expectations; an open-system calculation must instead report trace, positivity, and completely-positive trace-preserving evolution checks where that formalism applies.
- Grade: **ENGINEERING-FEASIBLE contract requirement**; no quantum solver was run in the water benchmark.
- Falsification condition: a final blueprint accepts a quantum result with a non-normalized/non-positive state, a non-Hermitian closed-system Hamiltonian without justification, missing solver provenance, or unexplained conservation residual.

### `CLM:QFT:DIMENSIONS:001` — quantities and dimensions

- Claim: every physical numeric field must bind a finite value to a named quantity, canonical unit, SI dimension vector, reference state/frame, uncertainty/tolerance, boundary, and measured/evaluated/modeled/derived status.
- Grade: **DEMONSTRATED metrological requirement**. BIPM's 2026 SI Brochure defines values as number × unit and derived dimensions as powers of base dimensions.
- Falsification condition: the system accepts a nonfinite value, unit mismatch, unitless dimensional quantity, or comparison of inequivalent dimensions.
- Current implementation: water uses pinned decimal strings and field-specific units successfully, but generic pathway energy is an unvalidated float.

## Stable assumptions and contradictions

### Assumptions

- `ASM:QFT:BOUNDARY:001`: the water ledger boundary is one stated reaction extent at 298.15 K and 1 bar; endpoints are at the reference temperature; only pressure-volume work is represented.
- `ASM:QFT:CHEMICAL-SCOPE:001`: pre-existing H2 and O2 feedstock is transformed chemically; no particle creation, nuclear reaction, isotope transformation, device, kinetics, yield, or synthesis rate is modeled.
- `ASM:QFT:ISOTOPE:001`: isotope composition and sample provenance are unresolved; conventional formula molar masses are bookkeeping inputs, not exact nuclide masses.
- `ASM:QFT:ENERGY:001`: ΔH is a thermodynamic state-function difference for the stated boundary, not minimum electricity, ΔG, ΔU, total upstream energy, device energy, or a complete relativistic energy ledger.
- `ASM:QFT:SYMMETRY:001`: applicability of a conservation law depends on the modeled interaction and boundary. C, P, CP, lepton flavor, baryon number, and other quantum numbers must not be blanket-labeled exact.

### Contradictions / dissent

- `CTR:QFT:MASS-VS-ENERGY:001` (**OPEN**): `rounded_mass_balance=true` may be mistaken for exact mass-energy conservation, but the rounding residual is far larger than `|ΔH|/c²`. Resolution: rename/scope the check as chemical bookkeeping and add a separate four-momentum/energy ledger when applicable.
- `CTR:QFT:PASS-VS-ENFORCEMENT:001` (**OPEN**): 26/26 targeted tests pass while four unsafe generic contract constructions are accepted. Test success and scientific enforcement coverage are different claims.
- `CTR:QFT:QUANTUM-NUMBERS:001` (**OPEN**): a blanket “all quantum numbers conserved” rule conflicts with the interaction-dependent status summarized by PDG. Electric charge is required; baryon/lepton/flavor/discrete symmetries need explicit applicability and evidence, not an unconditional boolean.
- `CTR:QFT:ENTHALPY-VS-DEVICE:001` (**RESOLVED FOR THIS LEDGER**): the output correctly leaves minimum electricity and upstream energy `null`; it must remain unresolved until a pathway, device, efficiency, and system boundary exist.

## Exact fail-closed contract proposed for Brahma

The following fields are required for every physical quantity; unknown values are explicit `null` with status `UNRESOLVED`, never NaN/Infinity or an invented zero:

```yaml
PhysicsQuantity:
  quantity_id: "QTY:<stable-id>"
  kind: "mass|amount|energy|enthalpy|gibbs_energy|internal_energy|work|charge|momentum|angular_momentum|temperature|pressure|time|dimensionless"
  value_decimal: "finite decimal string or null"
  status: "KNOWN|UNRESOLVED|NOT_APPLICABLE"
  unit: "canonical UCUM/SI token"
  si_dimension: {M: int, L: int, T: int, I: int, Theta: int, N: int, J: int}
  basis: "per_system|per_mol|per_kg|per_event"
  origin: "MEASURED|EVALUATED|MODELED|DERIVED"
  boundary_id: "BND:<stable-id>"
  reference_state_or_frame: "nonblank"
  uncertainty: {value_decimal: "finite or null", unit: "same dimension", coverage: "nonblank or unresolved"}
  source_ids: ["SRC:<stable-id>"]
```

```yaml
ConservationLedger:
  boundary:
    boundary_id: "BND:<stable-id>"
    system: "nonblank"
    environment: "nonblank"
    open_channels: ["matter|heat|work|radiation|field|momentum"]
    initial_state_id: "STATE:<stable-id>"
    final_state_id: "STATE:<stable-id>"
  process_class: "CHEMICAL|NUCLEAR|PARTICLE_QFT|CLOSED_QUANTUM|OPEN_QUANTUM|OTHER"
  checks:
    - constraint_id: "CNS:<stable-id>"
      law: "ELEMENT_COUNT|NUCLIDE_COUNT|ELECTRIC_CHARGE|FOUR_MOMENTUM|ANGULAR_MOMENTUM|BARYON_NUMBER|LEPTON_NUMBER|STATE_NORMALIZATION|TRACE|POSITIVITY|CPTP"
      applicability: "REQUIRED|NOT_APPLICABLE|UNRESOLVED"
      applicability_rationale: "nonblank"
      input_quantity_ids: ["QTY:<stable-id>"]
      exchange_quantity_ids: ["QTY:<stable-id>"]
      output_quantity_ids: ["QTY:<stable-id>"]
      residual_quantity_id: "QTY:<stable-id>"
      tolerance_quantity_id: "QTY:<stable-id>"
      status: "PASS|FAIL|UNRESOLVED"
      equation: "machine-readable expression"
      code_revision: "authenticated full commit id"
      input_manifest_sha256: "64 lowercase hex"
      independent_recalculation_ref: "RUN:<stable-id> or null"
      source_ids: ["SRC:<stable-id>"]
```

Blueprint-level acceptance rules:

1. Reject any NaN, Infinity, negative absolute energy/resource, implicit unit, invalid dimension, missing boundary, or tolerance with incompatible dimensions.
2. Reject `DEMONSTRATED`, `ENGINEERING_FEASIBLE`, or executable status unless every applicable conservation check is `PASS`, every material claim links to an immutable evidence package, and every critical unknown is either resolved or explicitly blocks progression.
3. `CHEMICAL` requires element and electric-charge balance. If isotope composition is unresolved, `NUCLIDE_COUNT` must be `UNRESOLVED`; no transmutation claim is allowed.
4. `NUCLEAR`/`PARTICLE_QFT` requires initial/final particle or nuclide identities, four-momentum and charge, interaction-specific quantum-number applicability, byproducts/radiation, uncertainty, and Mahesh escalation.
5. A boolean `conservation_laws_checked=true` is forbidden as evidence. PASS must derive from typed ledger terms and a stored calculation.
6. Energy kinds remain distinct: `delta_H`, `delta_G`, `delta_U`, heat, work, minimum electricity, actual device energy, and upstream energy cannot substitute for one another.
7. A quantum result cannot enter a final blueprint without state validity, solver/model/version, initial/boundary conditions, convergence/tolerance, and deterministic manifest/hash metadata.

## Required regression cases

- `QFT-REG-001`: reject negative, NaN, `+/-Infinity`, float, or unitless pathway energy.
- `QFT-REG-002`: reject dimensional addition/comparison such as kJ + mol or kg residual against a kJ tolerance.
- `QFT-REG-003`: reject missing system/environment boundary or undeclared heat/work/matter exchange.
- `QFT-REG-004`: reject nonzero H/O element residual for a chemical water pathway.
- `QFT-REG-005`: reject nonzero electric-charge residual.
- `QFT-REG-006`: with `isotope_status=UNRESOLVED`, reject `nuclide_conservation=PASS` and any isotope-specific output claim.
- `QFT-REG-007`: reject `CHEMICAL` pathway if atomic number, mass number, or particle content changes.
- `QFT-REG-008`: reject blanket baryon/lepton/flavor/discrete-symmetry PASS without process-specific applicability and sources.
- `QFT-REG-009`: reject caller-supplied all-true physics booleans without typed inputs, residuals, tolerances, calculation hash, and independent recomputation reference.
- `QFT-REG-010`: reject `DEMONSTRATED` blueprint without linked claim/evidence/conservation ledgers and authenticated provenance.
- `QFT-REG-011`: preserve water's current 1.11 ppm rounded-mass PASS but reject any inference that it verifies relativistic mass-energy conservation.
- `QFT-REG-012`: reject substitution of `ΔH=-285.830 kJ mol-1` for minimum electricity, total device energy, ΔG, or upstream energy.
- `QFT-REG-013`: closed-system state norm/trace outside tolerance fails; open-system non-positive or non-trace-preserving result fails unless the chosen formalism explicitly explains and validates it.
- `QFT-REG-014`: identical manifest + code + solver reruns must reproduce canonical output hash; a changed boundary/quantity/source must change the fingerprint.

## Sources and evidence grades

- `SRC:QFT:BIPM:SI-2026` — BIPM, *The International System of Units (SI)*, 9th edition, version 4.01, updated 2026. Authoritative metrology standard; accessed 2026-09-10. https://www.bipm.org/en/publications/si-brochure and https://doi.org/10.59161/AUEZ1291
  - Supports quantity = number × unit, dimension vectors, coherent derived units, and explicit uncertainty/reference-state labeling. Evidence grade: authoritative standard.
- `SRC:QFT:PDG:CONSERVATION-2024` — A. Pich and M. Ramsey-Musolf, “Tests of Conservation Laws,” in the 2024 *Review of Particle Physics*, revised April 2024. Current authoritative synthesis; accessed 2026-09-10. https://pdg.lbl.gov/2024/reviews/rpp2024-rev-conservation-laws.pdf
  - Supports interaction-dependent symmetry status, electric-charge conservation tests, and the caution that baryon/lepton numbers are not unconditional exact symmetries of every possible extension. Evidence grade: authoritative review with primary references.
- `SRC:QFT:NIST:WATER-SRD69` — NIST Chemistry WebBook SRD 69, water condensed-phase thermochemistry; accessed 2026-09-10. https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2
  - Reports liquid-water standard formation enthalpy `-285.830 +/- 0.040 kJ mol-1`. Evidence grade: evaluated reference data.
- `SRC:QFT:NBS:ROSSINI-1931` — F. D. Rossini, “The Heat of Formation of Water,” *Journal of Research of the National Bureau of Standards* 6 (1931), primary constant-pressure calorimetry; accessed 2026-09-10. https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf
  - Supports reaction sign, liquid phase, and approximately 285.9 kJ mol-1 heat-liberation scale, not the exact modern evaluated value. Evidence grade: primary experimental report.

## Vishnu and Mahesh disposition

- **Vishnu: REJECT / BLOCK contract freeze.** Water's pinned arithmetic is reproducible, but generic Brahma blueprints can assert demonstrated status and invalid energy/conservation metadata without computed evidence. Independent re-review is required after typed ledgers and regression tests are implemented.
- **Mahesh: ALLOW_SIMULATION only for this bounded read-only analytical work.** No physical execution, equipment control, hazardous material, nuclear/particle operation, or practical-creation claim is authorized or implied. Any nuclear/particle/transmutation pathway must remain research-only and undergo explicit safety/governance escalation.

## Blockers and next bounded work

1. Implement the typed quantity, boundary, conservation, and quantum-validity schemas above on the draft branch.
2. Bind them to Brahma claim/evidence ledgers and require calculated gate outputs, not caller booleans.
3. Add `QFT-REG-001..014`, rerun affected/full suites, then obtain independent skeptic and reproducibility review at the exact new head.
4. Keep Phase 1 `IN PROGRESS`; the safe-water manifest is a successful analytical ledger but not yet an integrated Brahma benchmark blueprint.

Provenance limitation: the supplied repository directory contained no `.git` metadata during this task, so this role could not independently execute `git rev-parse` to authenticate the assigned head. It instead bound evidence to the assigned head and recorded SHA-256 values for the inspected critical files:

```text
08a6c25ac4050cbb4d72106eca0d0126a46261bfc915c44e250138d58f2683c3  src/brahma/schemas.py
e611e50192e17999b1c07f4fa1fb35f7584913f93c59ea50ea0ac079ac912ba0  src/brahma/core.py
784d58943f995e298b2a1eeb7b332e17677749db6e2361217cdf221fe3d72805  src/council/physics_verifier.py
2f9ec42482fc710d6af46b502d9e9c6f05a8e15bbc546f1e288cbd082189b5df  src/simulation/water_reference.py
a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e  benchmarks/water_reference.json
9eb47087988a55c55d53841a122573708a45fe52c2b977a4cfaa23bf3189e1d6  research/cycles/2026-09-10-water-reference-output.json
```



---

## Full returned output — QFT experimentalist

# Project Om Council role report — QFT experimentalist

## Run identity and scope

- task_id: `phase1-initial/quantum_foundations_qft::experimentalist`
- team_id: `quantum_foundations_qft`
- role: `experimentalist`
- question: “Define the established conservation and quantum-physical constraints that Brahma Phase 1 must label explicitly in its computational blueprints.”
- accessed/review date: `2026-09-10`
- reviewed code revision supplied by orchestrator: `7ff36f13825f40adbd424b4e1eaa691b32e1b982` (PR #1)
- prior operations state supplied by orchestrator: `3795b71b672ab5a4565cf2ebccf13d5f527c7959`
- execution class: read-only analytical verification and verification-protocol design
- physical experiment or actuation: **none**

The word “experimentalist” identifies the Council role. This run did not perform, propose operating instructions for, or trigger combustion, synthesis, nuclear transformation, particle production, or any other physical process. The safe water work below is a deterministic accounting check against stored reference data, not a physical experiment and not evidence of practical matter creation.

## Decision

**Limited water analytical ledger: PASS. Brahma Phase 1 conservation-contract freeze: REJECT/BLOCKED.**

The current water benchmark correctly balances H and O atoms for `H2(g) + 0.5 O2(g) -> H2O(l)`, retains pre-existing H2/O2 feedstock, reports `isotope_status=UNRESOLVED`, distinguishes standard formation enthalpy from missing device/upstream energy, and explicitly labels the run analytical-only. Its 13 targeted tests passed.

That pass is narrower than a QFT or exact mass-energy verification. The benchmark's `0.00002 g mol-1` rounded conventional-molar-mass residual is about `6.29e3` times the enthalpy energy-equivalent mass and therefore cannot test relativistic mass-energy closure. Brahma must not call this tolerance-based bookkeeping “exact mass conservation.” It must add an explicit conservation ledger, process-class boundary, charge accounting, isotope/nuclide state, energy-system boundary, uncertainty-derived tolerances, and claim-level fail-closed rules before v0.1 contract freeze.

## Evidence ledger

All URLs were accessed on `2026-09-10`.

| Source ID | Source and role | Decisive content | Evidence class / grade | Limits |
|---|---|---|---|---|
| `SRC-QFT-EXP-001` | [Particle Data Group 2026, Tests of Conservation Laws](https://pdg.lbl.gov/2026/reviews/rpp2026-rev-conservation-laws.pdf) | Current authoritative review of experimental conservation-law tests; electric-charge conservation is associated with QED gauge symmetry; matter-neutrality tests constrain charge mismatch. It also states the assumptions under which CPT is exact in local Lorentz-invariant QFT. | Empirical literature + authoritative synthesis / `DEMONSTRATED` for the reviewed tests and established framework | Not a license to treat every global quantum number as exact. The same review distinguishes symmetry-dependent and experimentally limited laws. |
| `SRC-QFT-EXP-002` | [BIPM SI Brochure, 9th ed., v4.01](https://www.bipm.org/documents/20126/41483022/SI-Brochure-9.pdf) | Exact SI defining values: `c=299792458 m s-1`, `e=1.602176634e-19 C`, `N_A=6.02214076e23 mol-1`, `h=6.62607015e-34 J s`; one mole contains exactly `N_A` specified entities. | Authoritative metrological definition / `DEMONSTRATED` | Exact constants do not make sample molar mass or isotopic composition exact. |
| `SRC-QFT-EXP-003` | [NIST Chemistry WebBook, water](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2) | `H2O`, conventional molecular weight `18.0153`; evaluated `Delta_f H°[H2O(l)] = -285.830 +/- 0.040 kJ mol-1`. | Evaluated reference data / `DEMONSTRATED` as a reference value | The inspected page does not establish uncertainty coverage/covariance; enthalpy is boundary-specific and is not device energy. |
| `SRC-QFT-EXP-004` | [Rossini, “The Heat of Formation of Water”](https://nvlpubs.nist.gov/nistpubs/jres/6/jresv6n1p1_A2b.pdf) | Primary constant-pressure calorimetry: two sets of nine experiments at 25 °C and 1 atm; reported about `285.890 kJ mol-1` heat liberated for liquid water on its historical unit conversion. | Primary empirical report / `DEMONSTRATED` for sign, phase, and approximate scale | Historical experiment supports scale, not exact identity with the modern evaluated value or a modern device model. |
| `SRC-QFT-EXP-005` | [NIST Chemistry WebBook, hydrogen](https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740&Mask=1) and [oxygen](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Mask=1) | Formulae `H2`, `O2`; conventional molecular weights `2.01588`, `31.9988`. | Evaluated reference data / `DEMONSTRATED` | Conventional values average over composition; they are not nuclide-resolved masses. |
| `SRC-QFT-EXP-006` | [CIAAW 2024 standard atomic weights](https://ciaaw.org/atomic-weights.htm) | Normal-material intervals: H `[1.00784, 1.00811]`, O `[15.99903, 15.99977]`; composition variation prevents treating a single average as universal exact mass. | Current authoritative evaluated data / `DEMONSTRATED` | Applies to normal materials; sample-specific composition still needs provenance/measurement. |
| `SRC-QFT-EXP-007` | [CIAAW 2024 isotopic compositions](https://ciaaw.org/isotopic-abundances.htm) | H and O each have multiple naturally occurring isotopes with abundance ranges. | Current authoritative evaluated data / `DEMONSTRATED` | Representative terrestrial abundance ranges do not resolve a particular sample. |

No single source above proves a practical production system. `SRC-QFT-EXP-004` is empirical literature; `SRC-QFT-EXP-003/005/006/007` are evaluated data; `SRC-QFT-EXP-002` is a metrological definition; computations below are model output.

## Reproducible analytical checks (no physical experiment)

### Inputs and local provenance

- Stored manifest: `benchmarks/water_reference.json`, SHA-256 `a129fed47b37e03553ec113423fb279302d7e70c5d676d64d6ffa5594560256e`
- Evaluator: `src/simulation/water_reference.py`, SHA-256 `2f9ec42482fc710d6af46b502d9e9c6f05a8e15bbc546f1e288cbd082189b5df`
- Manifest-declared boundary: 298.15 K, 1 bar; one mole H2 plus 0.5 mole O2; stipulated one mole liquid-water endpoint; no physical device; minimum electricity and upstream energy `null`; isotopes unresolved.
- Command: `python -m src.simulation.water_reference`
- Result: `analytical_accounting_passed`; manifest canonical SHA-256 `6ff6a7af3ad3e07c394ba25b7cfb6d2fd63ba2db4ac13a545b3d3dfcddc65d65`.
- Targeted test command: `python -m unittest tests.test_water_reference`
- Result: **13/13 PASS** in 0.112 s.

### Independent Decimal calculation

Constants were transcribed from `SRC-QFT-EXP-002`. The reaction ledger used exact rational stoichiometric coefficients.

| Observable | Analytical output | Unit / interpretation |
|---|---:|---|
| H atom entities in 1 mol H2O | `1.204428152e24` | atoms, exactly `2 N_A` under the stipulated amount |
| O atom entities in 1 mol H2O | `6.02214076e23` | atoms, exactly `N_A` |
| Protons, assuming H and O identities | `6.022140760e24` | particles, `10 N_A`; independent of neutron/isotope count |
| Electrons for neutral H2O | `6.022140760e24` | particles, `10 N_A` |
| Positive / negative charge magnitudes | `+964853.3212331001840` / `-964853.3212331001840` | C; modeled net `0 C` |
| Atom-balance residuals | H `0`, O `0` | exact integer/rational counts |
| Stored conventional input mass | `18.01528` | g mol-1 H2O extent |
| Stored conventional product mass | `18.01530` | g mol-1 |
| Rounded formula-mass residual | `0.00002` | g mol-1; passes current bookkeeping tolerance `0.0001 g mol-1` |
| Standard formation enthalpy magnitude | `285830` | J mol-1 at the declared reference boundary |
| Enthalpy per molecule | `4.7463188157e-19` | J molecule-1 (`2.96241919585 eV molecule-1`) |
| `Delta H/c^2` energy equivalent | `3.1802876552e-12` | kg mol-1 = `3.1802876552e-9 g mol-1` |
| Rounded residual / `Delta H/c^2` | `6288.7393` | dimensionless |

`Delta H/c^2` above is an energy-equivalent comparison, **not** a direct molecular rest-mass defect: enthalpy includes the specified constant-pressure boundary and work convention. Exact relativistic closure would require a complete initial/final four-momentum and radiation/heat/work inventory with measurement covariance. The current rounded formula masses are too coarse for that purpose.

## Stable claim, assumption, contradiction, unknown, and dissent registers

### Claims

- `CLM-QFT-EXP-001` — A chemical water blueprint must conserve each element exactly in its stoichiometric graph and must conserve net electric charge. **Grade:** `DEMONSTRATED`; high confidence within ordinary chemistry/QED. **Falsifier:** any nonzero exact ledger residual or a verified charge-nonconserving transition.
- `CLM-QFT-EXP-002` — Total energy-momentum, not bare conventional rest-mass sums alone, is the correct closed-system conservation quantity; heat, radiation, work, and retained products must be inside or explicitly cross the boundary. **Grade:** `DEMONSTRATED`; high confidence in established local relativistic physics. **Falsifier:** reproducible closed-system four-momentum nonclosure beyond a preregistered full uncertainty budget.
- `CLM-QFT-EXP-003` — The current stored water artifact demonstrates deterministic source transcription and atom/enthalpy accounting only. It does not demonstrate kinetics, yield, purity, minimum electricity, total process energy, quantum dynamics, a device, or physical production. **Grade:** `DEMONSTRATED` by inspected artifact/test behavior; high confidence.
- `CLM-QFT-EXP-004` — With sample isotopes unresolved, Brahma may use clearly labeled conventional molar masses for a coarse chemical ledger but may not claim nuclide-resolved inventory, exact sample mass, nuclear balance, or isotope-specific water. **Grade:** `DEMONSTRATED` from CIAAW composition ranges; high confidence.
- `CLM-QFT-EXP-005` — Baryon number, lepton number, flavor, C, P, T, and CP must not be blindly declared exact universal constraints. A blueprint invoking particle/nuclear physics must name the applicable model, interaction, quantum numbers, known symmetry violations/limits, and evidence. **Grade:** `DEMONSTRATED` as a constraint on scientific labeling from PDG 2026; high confidence.

### Assumptions

- `ASM-QFT-EXP-001` — Water path is an ordinary chemical rearrangement of existing neutral H2 and O2, not nuclear transmutation or particle creation.
- `ASM-QFT-EXP-002` — Endpoint is stipulated as one mole H2O(l) at 298.15 K and 1 bar; conversion, kinetics, rate, yield, and purity are not predicted.
- `ASM-QFT-EXP-003` — Atomic numbers H=1 and O=8 define proton counts; neutral species define equal electron counts. Neutron counts remain unresolved because isotopes are unresolved.
- `ASM-QFT-EXP-004` — Heat sign is positive into the reacting system; only constant-pressure pressure-volume work is represented by the enthalpy convention.
- `ASM-QFT-EXP-005` — Local files correspond to the orchestrator-supplied PR head; the shared working copy contains no `.git` metadata, so this role could not independently authenticate the commit binding.

### Contradictions

- `CTR-QFT-EXP-001` — Calling the `0.0001 g mol-1` rounded mass tolerance an exact conservation-law test conflicts with the roughly `3.18e-9 g mol-1` enthalpy energy-equivalent scale. **Disposition:** unresolved in contract; must relabel as conventional formula-mass bookkeeping.
- `CTR-QFT-EXP-002` — A blueprint that says `isotope_status=UNRESOLVED` but asserts a unique exact molar mass or neutron inventory is internally contradictory. **Disposition:** fail closed.
- `CTR-QFT-EXP-003` — A standard formation enthalpy claim cannot simultaneously be labeled minimum electricity, actual device energy, or complete upstream energy. **Disposition:** fail closed; these fields remain separate and `null` when unknown.
- `CTR-QFT-EXP-004` — “No physical device/experiment” conflicts with any claim of achieved production, practical controllability, or matter creation. **Disposition:** reject the stronger claim.

### Unknowns

- `UNK-QFT-EXP-001` — Sample-specific H/O isotopic composition, neutron inventory, and provenance.
- `UNK-QFT-EXP-002` — Kinetics, conversion, yield, impurities, phase purity, and product metrology.
- `UNK-QFT-EXP-003` — Device topology, efficiency, startup/control energy, heat recovery, and upstream feedstock energy.
- `UNK-QFT-EXP-004` — Complete covariance and coverage interpretation for the evaluated thermochemical uncertainty.
- `UNK-QFT-EXP-005` — Immutable hashes of retrieved external source bytes.
- `UNK-QFT-EXP-006` — Exact relativistic initial/final energy-momentum ledger; not required for the coarse chemistry benchmark but required for any claim of exact mass-energy closure.

### Dissent preserved

- `DIS-QFT-EXP-001` — The present benchmark calls its rounded mass check “mass balance.” This role accepts it only as coarse conventional molar-mass consistency, not a direct conservation-law or QFT validation.
- `DIS-QFT-EXP-002` — Passing all current tests does not justify v0.1 contract freeze; tests encode the current contract and do not yet enforce all physical-label requirements below.

## Exact fail-closed Brahma requirements

For every applicable `BrahmaResearchBlueprint`, rejection must occur unless all mandatory fields validate:

1. **Process class:** enum `chemical_rearrangement | nuclear_transmutation | particle_process | unknown`. `unknown` rejects feasibility promotion. The water benchmark must be `chemical_rearrangement` using existing feedstock.
2. **Entity ledger:** canonical species IDs, formula, phase, integer charge in units of `e`, rational stoichiometric coefficients, amount and units, isotopologue/nuclide identity or explicit `UNRESOLVED`, and source IDs.
3. **Conservation matrix:** exact rational residuals for every element in chemical mode and every nuclide in isotope-resolved mode, plus net electric charge. Any nonzero residual rejects. Unresolved isotope state rejects nuclear or neutron-balance claims.
4. **Energy boundary:** system boundary, initial/final temperature and pressure, phases, heat/work sign conventions, and distinct `Delta U`, `Delta H`, `Delta G`, radiation, device energy, and upstream energy fields. Unknown values remain `null`; `null` forbids a complete-energy, minimum-electricity, or practical-feasibility claim.
5. **Relativistic claims:** any exact mass-energy or particle-production claim requires initial/final four-momentum, all emitted/absorbed quanta and reservoirs, solver/model identity, measurement/model covariance, and an uncertainty-derived closure tolerance. No default tolerance is allowed.
6. **Quantum-number applicability:** charge is always ledgered. Baryon/lepton/flavor/discrete symmetries are included only with the applicable interaction/model and PDG-grounded status; absence of applicability analysis rejects nuclear/particle pathways.
7. **Tolerance semantics:** atom/nuclide/charge bookkeeping uses exact arithmetic. Thermochemical comparison uses source uncertainty separately from numerical arithmetic tolerance. Conventional molar-mass rounding tolerance must be labeled non-relativistic bookkeeping.
8. **Evidence binding:** each material claim links to canonicalized sources and immutable retrieved-byte hashes (or explicitly records the absence); source type, access date, quantities, units, reference conditions, evidence grade, and uncertainty are mandatory. Source aliases cannot count as independent evidence.
9. **Claim-scope enforcement:** analytical/reference output may not be promoted to `DEMONSTRATED` physical production, safety, controllability, kinetics, or device performance. Unsupported stronger claims reject.
10. **Contradiction/unknown gates:** stable IDs, non-circular resolutions, dissent, falsification conditions, and unresolved critical assumptions are required. A critical unresolved item blocks freeze or feasibility promotion.
11. **Physical-world gate:** `physical_execution=false` is mandatory in this computational environment. Any request for actuation or hazardous progression is rejected and routed to Mahesh review outside this run.
12. **Matter-creation language:** a feedstock transformation must be labeled transformation/assembly. Claims of matter from nothing, practical universal matter creation, or controllability inferred from theoretical possibility are rejected as unsupported/speculative.

## Verification and falsification protocol for the next build

This is a software-only protocol:

1. Serialize the declared water reaction to an exact integer/rational stoichiometric matrix.
2. Independently recompute H, O, charge, and—only if resolved—nuclide residuals. Expected H/O/charge residuals are exactly zero; any nonzero value is a hard rejection.
3. Recompute mole/entity counts using exact `N_A`; require `2 N_A` H atoms and `N_A` O atoms per stipulated mole of H2O. This validates arithmetic, not a sample measurement.
4. Transcribe NIST `Delta_f H°` with its boundary and reported uncertainty. Require exact stored-value transcription for the deterministic fixture; evaluate scientific agreement against the reported source uncertainty, not the code's `1e-6 kJ mol-1` arithmetic threshold.
5. Inject invalid cases: missing feedstock, unbalanced atoms, charged input/output mismatch, isotope-specific claim with `UNRESOLVED`, nuclear label without nuclides, enthalpy relabeled as electricity/device energy, complete energy claim with `null` fields, and physical-production claim from analytical output. Every case must reject.
6. Replay twice from immutable manifest/source-package hashes; require byte-identical canonical output. Then have an independent reviewer authenticate the exact PR head and re-run the same commands.

## Vishnu and Mahesh gates

- **Vishnu:** `REJECT/BLOCK` for Phase 1 contract freeze. Limited water arithmetic is reproducible, but explicit QFT/conservation labels, source-byte CAS, uncertainty-derived tolerance semantics, exact entity/charge ledger, and authenticated exact-head independent review remain incomplete. Promotion may be reconsidered only after regression tests enforce requirements 1–12 and a different reviewer reproduces the exact head.
- **Mahesh:** `PASS` only for this read-only local analytical run. Any physical synthesis, hydrogen/oxygen handling, combustion, nuclear/particle pathway, external actuation, or claim of practical creation remains outside authorization and blocked pending dedicated hazard, legal-scope, and misuse review.

## Blockers and next work

1. Shared source directory lacks `.git`, preventing this role from independently proving that local bytes are commit `7ff36f...`; orchestrator must bind the report to authenticated Git blobs.
2. External pages were inspected live, but immutable retrieved-byte hashes are not stored in the benchmark evidence package.
3. Brahma lacks the mandatory conservation/entity/energy-boundary fields above and tests for their fail-closed behavior.
4. Next bounded build: implement these fields and negative regression fixtures on the existing draft PR, run affected tests plus the repository gate, then assign exact-head Vishnu reproducibility review. No physical experiment is proposed.

