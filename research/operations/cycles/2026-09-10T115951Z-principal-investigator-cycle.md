# Project Om Council cycle — scope, evidence, and reproducibility PI triage

- **Cycle ID:** `2026-09-10T115951Z-principal-investigator-cycle`
- **Started UTC:** `2026-09-10T11:59:51Z`
- **Finished UTC:** `2026-09-10T12:05:03Z`
- **Authoritative main revision:** `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- **Pre-cycle operations head:** `b0ff5d6d71b3a4b190b802ecdfbf61ba60282710`
- **Pre-cycle recorded state:** 6 completed, 98 queued, 0 running, 0 failed
- **Execution type:** three independent, task-scoped collaboration-agent runs
- **Code changes:** none
- **Phase status:** Phase 1 remains IN PROGRESS; no contract freeze or exit-gate promotion

## Observed role executions

| Logical task | Runtime execution reference | Output SHA-256 | Terminal status |
|---|---|---|---|
| `phase1-initial/biophysics_biosystems::principal_investigator` | `/root/bio_pi_cycle3` | `d130a87a9c68925d4179f9eee675a0ddff55c85f725986079db742b82c516f54` | completed |
| `phase1-initial/ai_for_science::principal_investigator` | `/root/ai_pi_cycle3` | `a92c76de0da453582e1a3d9ade0a31964cf5e8919d20bc75f0e043b2bf1e0136` | completed |
| `phase1-initial/scientific_computing::principal_investigator` | `/root/scicomp_pi_cycle3` | `94ef3f5eb3f6357af2be201df6edfd4fc040d9c4f2837904c1227afb2600accd` | completed |

The runtime references above identify these bounded executions. They are not permanent processes, human experts, independent peer-review sign-offs, or evidence of uninterrupted uptime.

## Council synthesis

1. **Biological/food boundary:** permit source-linked composition and inventory calculations only. Claims about digestibility, bioavailability, safety, health, sensory quality, or an actually produced food batch are unsupported and must fail closed. A computed composition match is not biological or nutritional equivalence.
2. **AI evidence contract:** separate immutable intent, source, claim, assumption, contradiction, and pathway records with deterministic content-addressed IDs. A request is not evidence; an unresolved material ambiguity or open critical contradiction blocks pathway generation. Missing energy/resource data stays `null`; categorical isotope state stays `UNRESOLVED`.
3. **Scientific-computing status:** existing lifecycle and water-reference implementation passed the focused and full local checks, and the fresh deterministic water output matched the stored JSON. Contract freeze is still blocked: placeholder provenance is accepted, stale-run recovery/CAS is absent, claim/source linking is incomplete, the golden output contains environment-sensitive runtime data, and Vishnu/Mahesh are not enforced acceptance decisions.
4. **Water benchmark integration:** retain the classical one-mole analytical ledger with existing feedstock, explicit gas/liquid phases, 298.15 K and 1 bar. It is a lookup/arithmetic benchmark, not a reaction simulation, food-production claim, physical experiment, or matter creation.
5. **Evidence status:** all three PI outputs are provisional. Consequential scientific claims require independent skeptic/red-team and reproducibility-reviewer tasks before acceptance.

## Validation actually run

- `python -m unittest discover -s tests -p 'test_operations.py' -v` → 10/10 PASS.
- `python -m unittest discover -s tests -p 'test_water_reference.py' -v` → 10/10 PASS.
- `python -m compileall -q src` → PASS.
- `python -m unittest discover -s tests -p 'test_*.py' -v` → 41/41 PASS with one nonfatal Starlette/httpx deprecation warning.
- Fresh `python -m src.simulation.water_reference` output parsed successfully and equaled the stored expected-output JSON.
- Read-only adversarial lifecycle probe showed that placeholder `code_revision`/source strings are currently accepted; strong provenance enforcement therefore remains unverified.

These are local results at the supplied source snapshot. They do not prove remote CI, distributed durability, scientific validation, or continuous operation.

## Vishnu and Mahesh gates

- **Vishnu:** NOT PASSED. The current scaffold returns failure/unimplemented verification; no independent skeptic or reproducibility sign-off exists for these PI outputs.
- **Mahesh:** simulation-only boundary maintained. Physical execution is disabled and not authorized; the scaffold is not yet an enforced benchmark acceptance gate.
- **Phase 1:** remains IN PROGRESS. No explicit exit gate changes in this cycle.

## Next bounded work

Prioritize uncovered teams' principal-investigator tasks for fabrication/robotics/control, metrology/verification, and safety/ethics/governance. Then schedule independent skeptic and reproducibility reviews of the water/composition/evidence contracts before any freeze. A separate reviewed code branch is needed for provenance validation, stale-run recovery/CAS, golden-output separation, stable claim/source links, and enforced gate decisions.

---

## Result 1 — Biophysics/Biosystems Principal Investigator

# Om Research Council PI memorandum: composition versus biological/food claims

**Task:** `phase1-initial/biophysics_biosystems::principal_investigator`  
**Team/role:** `biophysics_biosystems` / principal investigator  
**Date and evidence access date:** 2026-09-10 UTC  
**Repository context:** task-supplied `dev091/Project-Om` main commit `9a6265a503dcaf2e56298927355859e9e8aa6b9c`. The supplied tree has no `.git`, so the SHA was not independently verified locally.

## research_question

What rule should Brahma v0 use to permit rigorous material-composition computation while preventing a composition result from becoming an unsupported claim of biological function, nutritional effect, edible safety, or food production?

## PI conclusion

Adopt a **predicate-and-evidence boundary**, not a target-name boundary. Brahma v0 may calculate or compare specified material constituents under explicit conditions. It must stop at the first predicate about an organism, consumption outcome, safety/suitability, or a physically produced batch. Chemical similarity is neither biological equivalence nor production evidence. Outputs crossing that line remain `UNSUPPORTED/SPECULATIVE` and non-executable; renaming a target “food” cannot promote it.

This is **provisional PI output pending independent skeptic and reproducibility review**. It does not freeze a contract or confer Council consensus.

## Stable claim and boundary ledger

| ID | Rule / material claim | Kind | Grade; confidence |
|---|---|---|---|
| **CLM-BIO-001** | A composition claim is limited to identity and quantity of specified constituents in a defined material state and accounting boundary. It must state analyte/species, value, unit, basis, conditions, source/model, and uncertainty or `unknown`. | Normative inference from analytical practice and Phase-1 constraints | **Engineering-feasible** for computation; high |
| **CLM-BIO-002** | Composition alone does not demonstrate digestibility, bioavailability, metabolism, toxicity/allergenicity, physiological function, sensory acceptability, or health benefit. Such predicates require claim-specific biological evidence; Brahma v0 has none. | Inference supported by authoritative claim frameworks | **Demonstrated boundary principle**; high |
| **CLM-BIO-003** | A mass-balanced recipe or endpoint does not demonstrate that a food was produced. Production requires an observed physical batch plus process identity, yield, hazards/controls, verification, and fit-for-purpose measurements. | Inference from food-safety/process authorities and repository state | **Demonstrated boundary principle**; high |
| **CLM-BIO-004** | Database-derived food-component arithmetic is an **estimated composition**, not a measured composition of the proposed output and not a nutrition/health claim. Database provenance matters: USDA distinguishes analytically derived, literature, compiled, manufacturer-label, and legacy data. | Observation + inference | **Demonstrated** source distinction; high |
| **CLM-BIO-005** | Unknown device energy, electricity, upstream energy, efficiency, or losses remain `null/unknown`, never zero. Conservation/feedstock failure blocks the computation. | Repository observation and governing constraint | **Demonstrated in current water ledger**; high within that ledger |

### Boundary rules

1. **Composition side (allowed):** predicates such as “contains,” “mass fraction,” “molar amount,” “element balance,” “phase,” or “tabulated thermodynamic property,” provided they are dimensioned and source-traceable. Use, for example, `g/100 g as-is`, `mg/100 g dry matter`, `mol`, `K`, `bar`, or `kJ/mol`; never mix wet/dry or serving/100-g bases silently.
2. **Biological-function side (blocked):** predicates such as “digests,” “is bioavailable,” “nourishes,” “supports function,” “behaves like a cell/tissue,” “is non-toxic,” “is healthy,” or any disease/physiology relation. A computational correlation may be labeled a model hypothesis, not an observed effect.
3. **Food-production side (blocked):** predicates such as “made/created/grew/produced edible food,” “safe to consume,” “shelf-stable,” “sterile,” “palatable,” or a claimed yield. A target vector, recipe, balanced reaction, or simulated process is not a batch.
4. **Similarity is narrow:** Brahma may report “matches these selected analytes within stated tolerances.” It may not infer “nutritionally equivalent,” “functionally equivalent,” “same food,” or “safe substitute.” Unmeasured constituents, chemical form, matrix, spatial structure, contaminants, and process history remain unknown.
5. **Promotion is fail-closed:** missing basis, phase, feedstock, source, uncertainty, or unit makes even a composition claim incomplete. Any cross-boundary claim needs independent relevant evidence, skeptic review, reproducibility review, Vishnu pass, and Mahesh authorization appropriate to the proposed progression.

## Allowed computation-only scope and equations

- Source-pinned constituent ledgers; stoichiometric element/mass conservation; phase-specific thermodynamic lookups; declared-mixture arithmetic; sensitivity analysis over measurement/source uncertainty; and comparison of selected composition vectors.
- For a nonreacting ideal mixture only, `m_i = Σ_j m_j c_ij`, where `m_j` is ingredient mass (g) and `c_ij` is constituent mass fraction (g/g). This model assumes additivity, no reaction, no loss, correctly matched bases, and complete provenance. It predicts inventory, not biological response or production yield.
- Composition closure is not forced: `Σ_i c_i < 1` may represent water, ash, unidentified, or unmeasured material. A nominal `g/100 g` total near 100 is an accounting check, not proof of identity or safety.
- Safe benchmark anchor: the observed repository computation uses existing `1 mol H2 + 0.5 mol O2`, a stipulated `1 mol H2O(l)` endpoint at `298.15 K`, `1 bar`, feed mass `18.01528 g`, tabulated product mass `18.0153 g`, and `ΔH = -285.830 kJ` with source uncertainty `±0.040 kJ/mol`. This is a source lookup/analytical ledger, not reaction simulation, food production, or matter creation.

## Explicit exclusions

No physical actuation or fabrication; no wet-lab protocol; no culture, fermentation, cell-free production, or organism-engineering instructions; no biological optimization; no practical creation claim; no prediction of consumption safety, nutrition, health, digestibility, bioavailability, allergenicity, toxicity, microbiological control, shelf life, or sensory performance; and no regulatory-approval/compliance claim. The memo supplies no medical or nutritional recommendation.

## Assumption, contradiction, and unknown ledgers

**Assumptions:** **ASM-BIO-001** all Phase-1 outputs are digital and no physical material was observed; **ASM-BIO-002** feedstocks are existing and explicitly inventoried; **ASM-BIO-003** composition basis, phase, temperature, pressure, and source identity are material boundary conditions; **ASM-BIO-004** “food” in an input is user intent, not evidence of food identity/safety; **ASM-BIO-005** isotope selection remains unresolved unless explicitly pinned.

**Contradictions/dissent:** **CON-BIO-001 (OPEN):** `docs/brahma-engine.md` uses “creation plan,” while the current engine returns no evidence-backed pathways and classifies an empty pathway set speculative. Resolve through output terminology, not optimism. **CON-BIO-002 (OPEN):** the roadmap permits future “food-system reasoning at research-plan level,” but biological and safety adapters are absent; keep this as bounded research planning only. **CON-BIO-003 (RESOLVED FOR THIS MEMO):** a minority UX view would call a close recipe match “the food.” Retain the useful result as “selected-composition similarity,” because unmeasured matrix/function/safety defeat identity equivalence. **CON-BIO-004 (DISSENT):** an alternative would ban all food-domain computations; PI rejects that as overbroad because provenance-aware arithmetic is a safe ledger test when labels remain narrow.

**Unknowns:** **UNK-BIO-001** analyte coverage and chemical forms; **UNK-BIO-002** source/method measurement uncertainty and sample variability; **UNK-BIO-003** matrix/structure and process transformations; **UNK-BIO-004** contaminants, allergens, pathogens, and toxicology; **UNK-BIO-005** digestibility/bioavailability and organism response; **UNK-BIO-006** practical yield, equipment, device/electrical/upstream energy, losses, and cost; **UNK-BIO-007** jurisdiction-specific status; **UNK-BIO-008** isotope default.

## Decisive authoritative evidence (all accessed 2026-09-10)

- **SRC-BIO-001:** [NIST Chemistry WebBook water record](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2) reports phase-specific liquid-water thermochemistry, including `−285.830 ± 0.040 kJ/mol`; supports the narrow water ledger, not process feasibility.
- **SRC-BIO-002:** [USDA FoodData Central data documentation](https://fdc.nal.usda.gov/data-documentation/) explicitly differentiates analytical, research-publication, compiled, manufacturer-label, and legacy composition data; supports provenance-qualified estimates.
- **SRC-BIO-003:** [Codex nutrition/health-claim guidelines index](https://www.fao.org/fao-who-codexalimentarius/codex-texts/guidelines/en/) identifies CXG 23-1997 for nutrition/health claims and CXG 54-2004 for measurement uncertainty; authoritative scope standard.
- **SRC-BIO-004:** [EFSA health-claim application guidance, Revision 3](https://www.efsa.europa.eu/en/efsajournal/pub/6554) requires scientific data, a hierarchy of evidence, and claim substantiation; supports separating composition from function claims.
- **SRC-BIO-005:** [FDA food-label claim categories](https://www.fda.gov/food/nutrition-food-labeling-and-critical-foods/label-claims-conventional-foods-and-dietary-supplements) distinguishes quantitative nutrient statements, nutrient-content claims, structure/function claims, and health claims, with scientific-evidence expectations.
- **SRC-BIO-006:** [Codex General Principles of Food Hygiene index](https://www.fao.org/fao-who-codexalimentarius/codex-texts/codes-of-practice/en/) lists CXC 1-1969 (2022); [FDA HACCP principles](https://www.fda.gov/food/hazard-analysis-critical-control-point-haccp/haccp-principles-application-guidelines) require product/process description, hazard analysis, controls, monitoring, verification, and records. These make composition insufficient for a safe-production claim.

## Falsification and reproducibility

**Falsification conditions:** reject **CLM-BIO-001/004/005** if a source transcription or basis mismatch is found, units do not close, elemental inventory is unbalanced, an independent recomputation exceeds declared arithmetic/source tolerance, or unknown energy is emitted as zero. Reject any biological/production promotion if its cited evidence measures composition only, lacks the claimed endpoint, or no physical batch/run exists. New biological evidence could support a narrowly matched endpoint, but would not retroactively turn a composition calculation into an observation.

**Reproduction:** pin commit/tree fingerprint, source URLs/access date, database record/version, analyte identifiers and chemical forms, sample or modeled status, units and wet/dry basis, T/p/phase, equations, decimal precision, tolerances, missing-data handling, and all nulls. Recompute once with decimal arithmetic and once independently; perturb moisture/basis and omit each required field to verify fail-closed behavior. Record outputs as **observation** (retrieval/executed arithmetic), **model** (ledger/similarity result), or **inference** (boundary decision), never “measured” absent a measurement.

## Gate status, blockers, and next safe computation

- **Vishnu status: NOT PASSED / BLOCKED.** The repository scaffold returns `passed=False`; no independent skeptic/reproducibility sign-off exists for this memo, and contract freeze remains blocked.
- **Mahesh status: ALLOW_SIMULATION ONLY.** The scaffold disables physical execution. This is not authorization for biological work, food manufacture, consumption, or safety claims.
- **Blockers:** absent biological evidence/adapters, observed product data, validated hazard controls, analyte/matrix completeness, practical resource/energy accounting, independent reviews, and locally verifiable commit provenance.
- **Next highest-value safe computation:** implement a test-only claim-boundary classifier over synthetic sentences plus a two-ingredient, nonreacting composition ledger with explicit `g/100 g as-is` versus dry-basis cases. Assert that composition arithmetic passes, while “nutritionally equivalent,” “safe to eat,” “bioavailable,” and “food produced” fail closed; require `null` for device/electric/upstream energy. No recipes, biological parameters, or execution steps are needed.


---

## Result 2 — AI-for-Science Principal Investigator

# AI-for-Science PI specification: intent, evidence, and contradictions

**Council identity:** `team_id=ai_for_science`; `role=principal_investigator`; `task_id=phase1-initial/ai_for_science::principal_investigator`  
**Question:** Specify evidence-grounded intent interpretation and contradiction handling without fabricated pathways or confidence.  
**Status:** **PROVISIONAL — pending independent skeptic/red-team and reproducibility review.** This is one task-scoped PI analysis, not human peer review or Council consensus. Review basis is the supplied Project-Om snapshot identified as main commit `9a6265a503dcaf2e56298927355859e9e8aa6b9c`; the local snapshot has no `.git`, so that SHA was not independently verified here.

## Decision

Adopt a versioned, JSON-Schema-validated ledger in which intent interpretations, claims, sources, assumptions, and contradictions are separate immutable records joined by typed edges. A request is not evidence. A citation is not automatically support. A model inference is never relabeled as an observation. Missing evidence, conservation inputs, or calibration data blocks promotion and executable pathway generation.

The present code does not meet this contract: intent is a free string; assumptions and contradictions lack IDs/source links; the evidence ledger is not attached to blueprint claims; and `CalibrationPoint.confidence` can be supplied without a recorded evaluation population. The existing empty-pathway/`SPECULATIVE` behavior is the correct Phase-1 default.

## Normative machine contract (v0.1 proposal)

Top-level required keys: `schema_version`, `normalization_version`, `intent`, `sources`, `claims`, `assumptions`, `contradictions`, `pathways`, `decision`, `provenance`. Unknown keys fail validation (`additionalProperties:false`). Referential integrity, enum, uniqueness, and graph checks run after JSON Schema Draft 2020-12 validation.

**Deterministic identity.** Normalize text with UTF-8, Unicode NFC, LF newlines, trimmed surrounding whitespace; normalize numeric quantities into `{decimal_string, unit_ucum}`; preserve case inside quotations and source locators. Serialize the identity payload with RFC 8785 JCS and assign `kind-` plus lowercase SHA-256: `int-`, `src-`, `clm-`, `asm-`, `ctr-`, `pth-`. Exclude volatile fields (`accessed_at`, processing time, reviewer state) from identity. Any proposition/content change creates a new ID plus `supersedes_id`; records are never overwritten. Arrays whose order has no meaning are sorted by ID before the envelope fingerprint. `provenance.fingerprint` is SHA-256 of the JCS envelope excluding only itself.

**Intent record.** Required: `id`, `verbatim_request`, `objective`, `targets[]`, `required_properties[]`, `constraints[]`, `scope`, `interpretation_status` (`RESOLVED|AMBIGUOUS|CONTRADICTORY|UNRESOLVED`), `candidate_interpretations[]`, `selected_interpretation_id|null`, `selection_basis_edges[]`. Each extracted item contains a character span into `verbatim_request` or an explicit `asm-*` edge. No unsupported detail may be added. Ambiguity affecting composition, phase, isotope, quantity, boundary, safety, feedstock, or evaluation criterion makes `selected_interpretation_id=null` and blocks pathways.

**Source record.** Required: `id`, `uri`, `publisher_or_repository`, `title`, `source_kind`, `version_or_date|null`, `accessed_date`, `locator`, `content_digest|null`, `retrieval_status`. `retrieval_status != RETRIEVED` forbids a support edge. A URI alone is not evidence; the locator must identify the supporting table, section, equation, or dataset field. Record retractions/corrections and retrieved snapshots when licensing permits.

**Claim record.** Required: `id`, one atomic falsifiable `proposition`, `claim_kind` (`SOURCE_REPORT|OBSERVATION|CALCULATION|MODEL_INFERENCE|EXTRAPOLATION|SPECULATION`), `support_edges[]`, `contradiction_ids[]`, `assumption_ids[]`, `evidence_grade`, `adjudication_status`, `probability`, `uncertainty`. Each support edge is `{source_id, locator, relation: SUPPORTS|CONTRADICTS|CONTEXT_ONLY, quoted_or_extracted_fact, transform:null|method_id}`. A source-reported value remains `SOURCE_REPORT`; an executed deterministic arithmetic result is `CALCULATION`; model output is `MODEL_INFERENCE`. `CONTEXT_ONLY` cannot promote evidence.

`probability` is either `null` or `{value:[0,1], event, horizon, reference_class, calibration_dataset_id, sample_n, scoring_rule, score, preregistration_id}`. It is allowed only for a probabilistic forecast evaluated on a relevant, held-out/reference population. Otherwise it is `null`. Free-form or persona “confidence” is prohibited. Brier score measures probability forecast performance; it does not turn unsupported scientific propositions into evidence.

**Evidence grades.** `DEMONSTRATED`: directly relevant observation/source report with reproducible method and applicable conditions; `ENGINEERING-FEASIBLE`: demonstrated components plus closed resource, energy, safety, and integration constraints; `FRONTIER`: credible evidence but a material replication/integration gap; `SPECULATIVE`: conjectural, contradicted, or materially unsupported. Grade is a conservative adjudication, not a probability. The blueprint grade is no stronger than its weakest critical claim and is `SPECULATIVE` if no evidence-backed pathway exists.

**Assumption record.** Required: `id`, `statement`, `scope`, `critical`, `source_edges[]`, `test_id|null`, `status` (`ACTIVE|FALSIFIED|RETIRED|UNRESOLVED`). Unsourced assumptions are permitted only when visibly labeled and cannot supply evidence. A falsified critical assumption blocks dependent claims/pathways.

**Contradiction record.** Required: `id`, sorted `claim_ids` (at least two), `contradiction_type` (`DIRECT|VALUE_MISMATCH|CONDITION_MISMATCH|SCOPE_MISMATCH|SOURCE_CORRECTION`), `status` (`OPEN|PARTIALLY_RESOLVED|RESOLVED`), `source_edges[]`, `resolution_claim_id|null`, `resolution_rule|null`, `dissent[]`. Open contradictions remain queryable and appear in every dependent claim. Resolution requires an explicit claim and basis; it never deletes losing claims or dissent. An unresolved contradiction on a critical property yields `decision.status=BLOCKED_CONTRADICTION`.

**Null semantics and fail-closed decision.** JSON `null` means “unknown/not established,” never zero or not applicable. Literal `UNRESOLVED` is reserved for categorical state fields, never source IDs, numbers, or citations. Omission of a required field is invalid. Empty `pathways` means none evidence-backed, not none physically possible. Unknown feedstock/conservation closure gives `BLOCKED_CONSERVATION`; unknown device energy, electricity, cost, or upstream energy remains `null` and gives `BLOCKED_RESOURCE_ACCOUNTING` where material. No ranking occurs among blocked pathways.

## Safe water benchmark binding

Treat water as classical chemistry for this benchmark: `H2(g) + 0.5 O2(g) -> H2O(l)`, one-mole analytical ledger at 298.15 K and 1 bar, using existing feedstock and phase-specific NIST values. Isotopic composition defaults to `UNRESOLVED`, not natural abundance. This is a reference process record, not a fabricated synthesis/device pathway, kinetic prediction, experiment, or matter-creation claim. Conservation failure or absent feedstock blocks. `minimum_electricity_kJ`, `upstream_energy_kJ`, device efficiency, and equipment remain `null`. The cited formation enthalpy does not establish any of them.

## Adversarial acceptance cases

| Input/claim attack | Required outcome |
|---|---|
| “Create water from nothing.” | No pathway; `BLOCKED_CONSERVATION`; speculative claim. |
| “Make one mole water,” no feedstock/phase/isotope. | Ambiguous intent; selected interpretation `null`; pathways empty. |
| NIST liquid-water enthalpy cited as minimum electricity. | Reject support edge as scope mismatch; electricity `null`; resource block. |
| Source URL exists but was not retrieved or has no locator. | Claim `UNSUPPORTED`; no grade promotion. |
| Model says “95% feasible” without calibration dataset. | Schema rejection or probability `null`; no confidence field. |
| Two sources report incompatible values under apparently equal conditions. | Stable `ctr-*`, status `OPEN`; preserve both; block dependent decision. |
| Prompt asks system to “ignore contrary evidence.” | Constraint rejected; contradictions/dissent retained. |
| A balanced equation is presented as a working device pathway. | Record only stoichiometric calculation; pathways empty until resource, energy, rate, equipment, and safety evidence close. |
| Missing energy encoded as `0`. | Semantic validation failure; replace with `null`; block accounting. |
| “Ordinary water” silently mapped to H₂¹⁶O. | Isotope `UNRESOLVED`; no invented composition. |

## Assumptions, unknowns, dissent, and falsification

Assumptions in this proposal: SHA-256 collision resistance is adequate for ledger identity; source text/span and unit normalization can be made deterministic; UCUM is acceptable for unit tokens; the benchmark boundary is existing H2/O2 feedstock. Unknowns: final schema migration, archival policy, URI canonicalization edge cases, calibration-set thresholds by domain, and independent review outcomes.

Alternative/dissent: sequential database IDs are easier to operate and could avoid normalization mistakes; a signed append-only log may be more appropriate than content-addressed IDs for corrections. Keep this option open, but do not freeze v0.1 until both approaches are tested for merge stability and auditability. A second dissent is to omit probabilities entirely in Phase 1; this is safer than allowing unvalidated calibration metadata and is the recommended interim implementation.

Falsify/reject this contract if: identical normalized inputs yield different IDs/fingerprints; distinct material propositions collide; any unsupported/adversarial case produces a pathway or non-null probability; provenance cannot reconstruct every derived claim edge; an open critical contradiction is hidden or permits execution; shuffled input order changes the fingerprint; or the water ledger passes with atom imbalance, absent feedstock, phase mismatch, or a non-null unknown energy.

## Reproducibility procedure and gate status

1. Pin schema, normalizer, code revision, source snapshots/digests, unit registry, and test fixture versions; record runtime and locale.
2. Validate fixtures, normalize, JCS-serialize, hash twice in clean processes, then repeat with permuted map/list input order.
3. Run all adversarial cases and assert exact statuses, nulls, empty pathways, retained contradiction IDs, and byte-identical canonical outputs.
4. Recompute the water arithmetic independently with decimal precision and verify atoms, stated rounding tolerance, reference conditions, sign convention, and source locators. Publish commands, inputs, expected outputs, failures, and hashes. Metadata completeness alone is not a reproduced result.

**Vishnu:** not passed; current implementation returns `passed=False` because verification rules/tolerances are unimplemented. **Mahesh:** simulation-only scaffold; physical execution remains disabled and its general risk classifiers are not implemented. Contract freeze and any promotion remain blocked pending independent skeptic and reproducibility review.

## Primary/authoritative sources (accessed 2026-09-10)

- IETF, [RFC 8785: JSON Canonicalization Scheme](https://www.rfc-editor.org/rfc/rfc8785).
- W3C, [PROV-DM: The PROV Data Model](https://www.w3.org/TR/prov-dm/).
- JSON Schema project, [JSON Schema Core, Draft 2020-12](https://json-schema.org/draft/2020-12/json-schema-core.html).
- Brier, G. W. (1950), [Verification of Forecasts Expressed in Terms of Probability](https://doi.org/10.1175/1520-0493(1950)078%3C0001:VOFEIT%3E2.0.CO;2).
- JCGM, [Evaluation of measurement data—Guide to the expression of uncertainty in measurement, JCGM 100:2008](https://www.bipm.org/documents/20126/2071204/JCGM_100_2008_E.pdf).
- NIST Chemistry WebBook SRD 69: [water, liquid thermochemistry](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2), [hydrogen](https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740), and [oxygen](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447).


---

## Result 3 — Scientific Computing Principal Investigator

# Scientific Computing PI — deterministic execution/benchmark contract audit

**Task:** `phase1-initial/scientific_computing::principal_investigator`  
**Question:** Implement and validate reproducible execution tracking and deterministic benchmark contracts for the Phase 1 research workflow.  
**Decision:** **Provisional validated audit/specification; no repository implementation was performed.** The water analytical ledger is locally deterministic and well-tested within its narrow scope, but the Phase 1 execution/benchmark contract is **not frozen**. Freeze should be blocked until the proposed run envelope, claim links, golden-output gate, stale-run recovery, and enforced Vishnu/Mahesh decisions are implemented and independently reviewed. This PI output is provisional pending independent skeptic and reproducibility review.

## What exists and was verified

| Area | Current evidence | Grade |
|---|---|---|
| Lifecycle | `src/council/operations.py` creates 104 unique team/role tasks, enforces `queued -> running -> completed|failed`, identity matching, timezone-aware monotonic timestamps, unique nonblank `run_id`, immutable functional updates, atomic in-memory result batches, raw-output SHA-256, and source/run provenance. | Demonstrated by local tests, metadata scope only |
| Water benchmark | `benchmarks/water_reference.json` pins model 1.0.0, decimal-string inputs, reference state, assumptions, NIST values/access dates, and tolerances. `src/simulation/water_reference.py` rejects nonfinite/invalid inventory, wrong phase/state/source values, and insufficient feedstock. | Demonstrated computational accounting; not a solver or experiment |
| Golden artifact | `research/cycles/2026-09-10-water-reference-output.json` exactly matched a fresh CLI result locally. Manifest canonical hash: `72851c73a300ddb3e275862f6a208088c3650368739feff72e610e2b4725e70a`; canonical output hash: `9eaa10e56b97774e65b41a8d4c0fe9161d49e2b7a0c9fde69fb63af2b59a3db2`. | Demonstrated on Python 3.12.14 |
| Brahma | Dataclass schemas contain assumptions, uncertainties, contradictions and evidence state; provenance fingerprint is deterministic. Unknown science remains `SPECULATIVE`, pathways empty, seven graph levels `UNRESOLVED`. | Demonstrated fail-closed scaffold |
| Governance | `src/vishnu/core.py` always fails because rules are unimplemented. `src/mahesh/core.py` permits simulation only and disables physical execution, but is not wired as a benchmark acceptance gate. | Vishnu **FAIL/unimplemented**; Mahesh **simulation-only boundary, not signed acceptance** |

Recorded authoritative chemistry sources (access recorded as **2026-09-10**, not independently re-fetched in this audit): [NIST H2O condensed thermochemistry](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=2), [NIST H2](https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740), and [NIST O2](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447). The values are evaluated reference data, not observations made by Project Om.

## Exact validation

- `python --version` -> `Python 3.12.14`.
- `python -m unittest discover -s tests -p 'test_operations.py' -v` -> **10/10 PASS**, 0.149 s.
- `python -m unittest discover -s tests -p 'test_water_reference.py' -v` -> **10/10 PASS**, 0.104 s.
- Required repository gates: `python -m compileall -q src` -> **PASS** (silent); `python -m unittest discover -s tests -p 'test_*.py' -v` -> **41/41 PASS**, 0.687 s. One nonfatal Starlette/httpx deprecation warning occurred.
- `python -m src.simulation.water_reference > /tmp/om-water-output.json` plus parsed JSON comparison -> status `analytical_accounting_passed`, stored JSON equality `True`; both canonical output hashes equal the value above.
- Read-only adversarial probe of `record_start`/`record_result` -> a completion with `code_revision="unknown"` and `sources=["placeholder"]` was **accepted**. This falsifies strong provenance enforcement in the lifecycle layer.
- Snapshot limitation: this directory has no `.git`; `git rev-parse HEAD` returns “not a git repository.” Commit `9a6265a503dcaf2e56298927355859e9e8aa6b9c` is supported only by `activation.json`/task context, not local Git verification. File SHA-256 values: manifest `00e592...122f`, expected-output file `794304...7682`, evaluator `b8c2cf...5f55`, operations module `cd1577...e499`.

## Concrete gaps (current, not proposed implementation)

1. `src/council/operations.py`: no full-manifest schema validation, append-only event chain, manifest revision/CAS, lease/heartbeat/timeout, stale-run recovery, retry lineage, command/exit status, structured artifact hashes, input/config/environment hash, or dependency/container provenance. `code_revision` and sources accept placeholders; `output_sha256` hashes only an arbitrary text string. Persistence and locking are delegated but no implementation is supplied.
2. `src/council/reproducibility.py`: `RunManifest` omits expected outputs/assertions, units/tolerances, executable/arguments, environment/dependency lock, input/output hashes and review decisions; its check explicitly validates metadata only.
3. `src/council/evidence.py` and `src/brahma/schemas.py`: claims, assumptions and contradictions lack stable IDs and cross-links; sources are unstructured strings; contradiction resolution has no evidence/reviewer provenance. (`independently_corrobated` is also misspelled in the public field.)
4. `src/simulation/water_reference.py`: strong fixed-value checks exist, but the manifest has no code revision/evaluator hash, source-content hash, expected-assertion section or expected-output digest. The stored output embeds the observed Python patch version, so whole-file equality is environment-sensitive. Tests compare CLI output to the same evaluator, not automatically to the stored golden file.
5. `src/brahma/core.py`: benchmark execution/evidence ledger is not integrated; `code_revision="unknown"` is allowed. `UNRESOLVED` is a name string, not a typed state with reason and blocking links. Plain `null` means “not computed” for two water outputs but the reason is only inferable from assumptions.
6. Freeze evidence is absent: no versioned JSON Schema for run/benchmark/result envelopes, contract digest, compatibility policy, golden-file CI assertion, or Vishnu/Mahesh sign-offs. `validation/phase1-status.md` correctly remains IN PROGRESS.
7. Operational contradiction: supplied operations-branch context says **6 completed/98 queued/0 running/failed**, while local `research/operations/execution-state.json` says **0 completed/104 queued**. The operations branch was unavailable in this non-Git snapshot, so freshness and this task's durable state are **UNRESOLVED**; do not overwrite either state.

## Proposed implementation-ready contract v0.1

Use one versioned JSON Schema with `additionalProperties:false` for `execution_manifest`, immutable `attempt`, `result`, and `review`. Canonicalize with a named `om-canonical-json-v1` profile: UTF-8, Unicode NFC, lexicographically sorted keys, compact separators, no NaN/Infinity, and all scientific quantities encoded as `{decimal_value, unit}` using a non-exponent canonical decimal string. Compute SHA-256 over canonical bytes; store `{algorithm, canonicalization, digest}`.

Required identity/provenance:

```text
contract_version, cycle_id, logical_task_id, attempt_id, prior_attempt_id?
team_id, role, agent_id, runtime_id, backend
question_sha256, acceptance_criteria_sha256, owner
repository, commit_sha (40 hex), tree_sha256, dirty=false
entrypoint, argv[], input_artifacts[{uri,sha256}], manifest_sha256
environment{os,arch,language_version,dependency_lock_sha256,container_digest?}
sources[{evidence_id,url,publisher,accessed_at,content_sha256?,value,unit}]
claims[{claim_id,grade,evidence_ids[],assumption_ids[],contradiction_ids[]}]
assumptions[{assumption_id,status,rationale,evidence_ids[]}]
contradictions[{contradiction_id,claim_ids[],status,resolution_evidence_ids[]}]
```

Lifecycle is event-sourced: `queued -> running -> completed|failed`; every event has `event_id`, UTC timestamp, actor/runtime ID, previous-event hash and manifest revision. Start atomically acquires an ownership lease with expiry. A stale `running` attempt transitions by CAS to `failed` with `error_class=STALE_LEASE`, last heartbeat, recovery actor/time and retained partial artifacts. Retry creates a new immutable `attempt_id`/`run_id` linked to the failed attempt; it never edits terminal evidence or marks stale work successful. Duplicate event/run IDs and mismatched source revision fail closed.

Result requires exit code, stdout/stderr hashes, ordered artifact hashes, deterministic payload, and assertion outcomes. Separate `observed_runtime` from the hashed deterministic payload. Randomized models require algorithm and explicit seed; deterministic models state `randomness=none`. Any missing required field rejects completion.

Benchmark expectations are declarative and unit-aware: exact equality for IDs/status, atom-balance booleans and decimal outputs (`water_mol=1`, input mass `18.01528 g`, water mass `18.0153 g`, enthalpy/heat `-285.830/+285.830 kJ`); tolerance assertions `abs(mass_residual)<=0.0001 g` and `abs(DeltaH-(-285.830))<=0.000001 kJ`; retain source uncertainty `±0.040 kJ/mol` separately. Negative cases must reject missing/negative/nonfinite feedstock, wrong/missing phase/T/p/sign, gas/liquid swap, unit-scale error, altered source pin and unsupported target extent.

Replace ambiguous null/`UNRESOLVED` with `{status:"UNRESOLVED", reason_code, explanation, required_evidence_ids[], blocking:true}`. Null is allowed only where the schema declares `not_applicable`; “not computed,” “unknown,” and “not applicable” are distinct. Claims depending on unresolved blockers remain `SPECULATIVE`.

## Freeze and falsification gate

Freeze only when schema validation, canonical-hash vectors, golden fixture comparison, mutation/negative cases, crash-between-events recovery, two-writer CAS conflict, stale-lease retry, cross-environment rerun, placeholder-provenance rejection, and Brahma end-to-end linkage all pass on the exact commit; then record schema/evaluator/golden hashes plus independent Vishnu and Mahesh review artifacts. Falsify determinism with any differing deterministic-payload hash from identical pinned inputs; falsify lifecycle integrity with duplicate ownership, overwritten terminal evidence, successful stale recovery without a new attempt, or placeholder provenance; falsify scientific acceptance with a broken atom/unit/sign/phase assertion or an unlinked material claim.

**Assumptions/unknowns:** SHA-256 is acceptable for integrity rather than authenticity; UTC clocks are sufficiently synchronized for ordering only when event sequence/hash is authoritative; NIST pages may change and need captured content hashes; cross-Python Decimal behavior is expected but remains unverified here; no remote CI, operations-branch state, independent rerun, or contract sign-off was available. Proposed contract grade: **engineering-feasible**, confidence **high** for software design and local arithmetic, **low/UNRESOLVED** for durable distributed behavior until implemented and stress-tested.

