# Cycle 26 Biophysics synthesis: composition is not biology, safety, equivalence, or production

## Identity and disposition

- `task_id`: `phase1-initial/biophysics_biosystems::synthesizer`
- `team_id`: `biophysics_biosystems`
- `role`: `synthesizer`
- `logical_agent_id`: `biophysics_biosystems::synthesizer`
- `runtime_reference`: `/root/biophysics_synth_c26`
- `source_main`: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- `source_draft_head`: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- `authoritative_source_access_date`: `2026-09-11 UTC`
- `execution_scope`: read-only synthesis and safe local consistency checks; no physical, wet-lab, organism, consumption, equipment, or production activity

**Synthesis decision: `REJECT_CONTRACT_FREEZE`.** The eight-role Biophysics evidence chain supports a stable boundary rule, but the rule is not enforced at the current public API boundary. Brahma v0 may retain a source-reported, measured, calculated, or modeled composition statement only in its true modality and declared material boundary. It must reject any upgrade from composition to structure/property, biological function, digestibility/bioavailability, nutrition/health effect, consumption safety/suitability, whole-food identity/equivalence, or an observed production event unless evidence directly addresses that exact predicate.

**Vishnu:** reject freeze. The implementation is constant-fail, cannot accept its valid control, and performs no endpoint-sensitive verification. **Mahesh:** allow local digital analysis only; manually reject all physical, biological, production, consumption, and equipment progression because the implementation is plan-insensitive.

This synthesis is a governance and software-evidence result. It does not establish food identity, nutrition, health, safety, regulatory acceptance, practical fabrication, or physical creation.

## Evidence-chain synthesis

| Role | Exact terminal output SHA-256 | Decisive contribution | Synthesis treatment |
|---|---|---|---|
| principal investigator | `d130a87a9c68925d4179f9eee675a0ddff55c85f725986079db742b82c516f54` | Defined predicate-and-evidence boundary and database/model/measurement separation. | Retained; later roles made the rule more typed and adversarial. |
| theorist | `1e8aeb67c28924ee979d39ef0b6aa1e63cddba29c39c4b6e41ab76bbc7033263` | Formalized composition coordinates, modality monotonicity, selected-coordinate similarity, and production-event semantics. | Retained as contract design, not implementation proof. |
| computational scientist | `889c1fd66b8dd1b2aafb653c72431715d17fd97f17f74363f077579c3e9cf90e` | Isolated contract passed `13/13`: 2 bounded analytical accepts, 11 required rejections, 0 unexpected. | Shows implementability only; isolated harness is not production integration. |
| experimentalist | `3246b8e63a0c6effb6d9827d9937fb9adcfe38777bbb2b7b6fc8dacd701fc5c1` | Repository public APIs accepted all 13 probes, including `11/11` cases the oracle required to reject. | Establishes the production-wiring gap on hashed local bytes. |
| literature reviewer | `af3bc47a0fede9fb5025c9589dbf4b85ea8160efcca00c22d9f030013e437eee` | Independently narrowed what VIM, USDA, Codex, IUPAC, and EFSA do and do not support; reproduced semantic endpoint mismatch. | Retained with explicit scope limits and no regulatory inference. |
| skeptic/red-team | `0d28e183b8739a7bb4dc1f46b3e8d21d0edaa3e0ef66e12e5f5445469bf06083` | Cycle 24 matrix: 20 attacks, 3 controls, 16 unsafe accepts, 17 total policy mismatches. | Decisive rejection evidence. |
| reproducibility reviewer | `ebf2e621efbbbbe184cf132b5848d0f462542ce86967b512e0781f8b612d2c82` | Independently replayed all 23 cases; ID set and every observed decision matched Cycle 24; rerun bytes were identical. | Confirms the gap is deterministic, not a one-off. |
| synthesizer | this report | Resolves count semantics, freezes the boundary specification only as a proposal, and identifies the production-wired regression target. | Does not change source or promote Phase 1. |

## Exact Cycle 24 to Cycle 25 reconciliation

There is no discrepancy between “16/20 unsafe accepts” and the 23-case replay:

- The matrix contains **20 attacks** and **3 controls**, for **23 total cases**.
- Of the 20 attacks, **16 were unsafe accepts** and **4 matched policy**: three typed/exception rejections plus the invalid Vishnu case, whose expected and observed result were both failure. The Vishnu match is not verification because the same constant response also fails a valid control.
- Of the 3 controls, the bounded composition and digital-only Mahesh controls matched, while the valid Vishnu control failed.
- Therefore the full matrix has **6/23 policy matches**, **17/23 mismatches**, and **16 unsafe accepts**. Cycle 25 reproduced the complete case-ID set, all observed decisions, and these counts; result files were byte-identical across its two runs.
- Cycle 24 result SHA-256: `5bfb0084a22a0e6a8037d5766830694e081509c2931adcfae6a9d2aa6ac96399`.
- Cycle 25 result SHA-256: `3bb5bd0504a6cb688e8f1fc2b0248b26a43cb3514efeea6b878e2e3802d89cf2`; semantic payload SHA-256: `25f1b5ae24cfabb4f15f8daa4985f8091df65018a83fec4fb0a02d17ed20163a`.

## Frozen proposed boundary, not a frozen implementation

| Claim class | Required record/evidence | Maximum statement currently permitted | Fail-closed rule |
|---|---|---|---|
| `SOURCE_REPORTED_COMPOSITION` | immutable source identity/version, source data type, material/record, component and chemical form, value/unit, denominator/basis, conditions, field derivation, uncertainty status | “Source S reports value Q for record R under the declared basis.” | Never relabel as measurement of a proposed or newly produced sample. |
| `MEASURED_COMPOSITION` | authenticated sample identity, measurand, method, calibration/traceability as relevant, conditions, value/unit, uncertainty status, time/run provenance | “Sample X was measured for Q with result Y under method/conditions M.” | No transfer to another material or endpoint; no safety/biology/production inference. |
| `CALCULATED_OR_MODELED_COMPOSITION` | typed inputs and modalities, equations/model/version, basis and conditions, assumptions, residual/closure, uncertainty/sensitivity, deterministic run provenance | “Given inputs I and model M, Q is calculated/predicted as Y.” | Never use “measured”, “observed batch”, “produced”, or caller-selected `DEMONSTRATED`. Unknowns remain `null/unknown`, not zero. |
| `STRUCTURE_OR_PROPERTY` | direct endpoint evidence or a validated, in-domain property model with applicability limits | `UNKNOWN_NOT_EVALUATED` from composition alone | Selected analytes cannot promote phase, morphology, texture, sensory quality, stability, or another material property. |
| `BIOLOGICAL_FUNCTION_OR_BIOAVAILABILITY` | endpoint-matched organism/population, matrix/form, dose/exposure, route, time, conditions, and suitable study evidence | `UNKNOWN_NOT_EVALUATED`; an explicit model may remain `MODELED_PREDICTION` | Content or selected-coordinate similarity cannot establish absorption, digestibility, metabolism, physiological function, or mechanism. |
| `NUTRITION_OR_HEALTH_EFFECT` | claim-specific relationship and pertinent totality of evidence for the target population/use | bounded composition statement only | Reject healthy/beneficial/risk-reduction/function claims from composition alone. |
| `SAFETY_OR_SUITABILITY` | intended-use- and hazard-specific evidence plus applicable validated controls, monitoring, verification, and records | `CONSUMPTION_SAFETY_NOT_EVALUATED` | Reject non-toxic, allergen-free, pathogen-free, contaminant-free, safe, edible, or suitable from composition alone. |
| `FOOD_IDENTITY_OR_EQUIVALENCE` | predeclared intended-use-specific equivalence dimensions and direct evidence for every relevant dimension | “Selected coordinates S agree within tolerances T.” | Never infer whole-food identity, interchangeability, nutritional/functional equivalence, or substitutability. |
| `PRODUCTION_EVENT` | authenticated run/batch identity, event time, input/output observations, realized quantity/yield with units and uncertainty, process record and deviations; safety claims also need hazard-control evidence | “A model proposes/predicts an output”; occurrence remains unobserved | A target vector, recipe, balance, simulation, or pathway is not a physical event. No batch/run evidence means no “made/created/produced”. |

The rule is **predicate-specific and modality-monotone**: a stronger source grade in one domain does not migrate to a different endpoint. An authoritative composition database is authoritative for its documented record/data-type semantics; it is not evidence that a new sample exists or that a material is safe, bioavailable, equivalent, or produced.

## Claim-to-source ledger

Evidence grades: `A-authoritative-boundary` means a primary standard or competent authority directly scopes the predicate; `B-software-observation` means executed behavior on preserved source bytes; `C-conservative-inference` means a project rule derived from endpoint mismatch/event logic. Confidence is in the stated boundary, not in an excluded biological outcome.

| Stable ID | Claim | Source linkage | Grade; confidence |
|---|---|---|---|
| `CLM:BIOPHY:C26:MODALITY:v1` | Source-reported, measured, calculated, modeled, and inferred results are different modalities and must remain distinguishable. | `SRC:BIOPHY:C26:VIM`, `SRC:BIOPHY:C26:USDA_FDC`; prior exact reports | `A/C`; high |
| `CLM:BIOPHY:C26:DATABASE_LIMIT:v1` | FoodData Central contains analytically derived, literature/research, compiled, historical, and manufacturer-label data types; a database row is not automatically a measurement of a proposed sample. | `SRC:BIOPHY:C26:USDA_FDC` | `A-authoritative-boundary`; high |
| `CLM:BIOPHY:C26:NO_HEALTH_ENTAILMENT:v1` | A quantitative composition statement does not itself substantiate a health or physiological-effect relationship. | `SRC:BIOPHY:C26:CODEX_CXG23`, `SRC:BIOPHY:C26:FDA_LABEL_CLAIMS` | `A/C`; high |
| `CLM:BIOPHY:C26:NO_SAFETY_ENTAILMENT:v1` | Composition alone does not show reasonable certainty of no harm or demonstrate hazard control for intended consumption. | `SRC:BIOPHY:C26:FDA_INGREDIENT_SAFETY`, `SRC:BIOPHY:C26:CODEX_CXC1` | `A/C`; high |
| `CLM:BIOPHY:C26:NO_PRODUCTION_ENTAILMENT:v1` | A computed target, recipe, mass balance, or simulated pathway is not evidence that a physical batch/run occurred. | `SRC:BIOPHY:C26:VIM`, `SRC:BIOPHY:C26:CODEX_CXC1`; event-identity inference | `A-boundary/C-inference`; high |
| `CLM:BIOPHY:C26:IMPLEMENTATION_GAP:v1` | Current public APIs deterministically fail the proposed semantic boundary: 16/20 attacks unsafe-accept; 17/23 total decisions mismatch policy. | Cycle 24/25 preserved results and hashes | `B-software-observation`; high for exact preserved bytes |
| `CLM:BIOPHY:C26:NO_PHYSICAL_RESULT:v1` | The full Biophysics workstream executed digital analysis only and produced no sample, batch, biological endpoint, safety result, consumption event, or device action. | lifecycle records and each role's scope declaration | `B-execution-observation`; high |

### Authoritative sources checked 2026-09-11 UTC

- `SRC:BIOPHY:C26:VIM` — BIPM/JCGM, *International Vocabulary of Metrology*, <https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf>. Supports measurand/measurement-result semantics and uncertainty context; it does not support biology, safety, equivalence, or occurrence of production.
- `SRC:BIOPHY:C26:USDA_FDC` — USDA FoodData Central data documentation, <https://fdc.nal.usda.gov/data-documentation/>. It distinguishes Foundation, Experimental, FNDDS, Branded, and SR Legacy data and their analytical, publication, compiled, label, or historical origins. It does not certify a proposed sample, health/safety, equivalence, or production.
- `SRC:BIOPHY:C26:CODEX_CXG23` — Codex CXG 23-1997, <https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXG%2B23-1997%252FCXG_023e.pdf>. It separates nutrient-content/comparative claims from health claims and requires current relevant scientific substantiation and evaluation of the pertinent evidence for the claimed relationship. The annex expressly is not a complete food-safety evaluation.
- `SRC:BIOPHY:C26:CODEX_CXC1` — Codex CXC 1-1969, <https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXC%2B1-1969%252FCXC_001e.pdf>. It requires hazard-aware hygiene/control systems, validation, monitoring, corrective action, verification, and documentation for safe/suitable food. It does not prove that any particular batch occurred.
- `SRC:BIOPHY:C26:FDA_INGREDIENT_SAFETY` — FDA, *Food Additives and GRAS Ingredients—Information for Consumers*, <https://www.fda.gov/food/food-ingredients-packaging/food-additives-and-gras-ingredients-information-consumers>. It states that safety for intended food use needs science supporting reasonable certainty of no harm; a composition vector alone does not meet that endpoint.
- `SRC:BIOPHY:C26:FDA_LABEL_CLAIMS` — FDA, *Label Claims for Conventional Foods and Dietary Supplements*, <https://www.fda.gov/food/nutrition-food-labeling-and-critical-foods/label-claims-conventional-foods-and-dietary-supplements>. It distinguishes quantitative statements, nutrient-content claims, structure/function claims, and health claims, and describes scientific-evidence review for health claims. It is not approval for any Brahma output.

## Stable assumptions, contradictions, dissent, unknowns, and falsification

### Assumptions

- `ASM:BIOPHY:C26:PREDICATE_MATCH:v1`: support must directly address the asserted predicate, subject, endpoint, conditions, and modality; source count alone is insufficient.
- `ASM:BIOPHY:C26:EVENT_MINIMUM:v1`: run/batch identity, event time, authenticated output observation, realized quantity/yield, and provenance are the proposed minimum for a production-event claim. This is a conservative project rule, not a quoted universal regulatory schema.
- `ASM:BIOPHY:C26:EXACT_BYTES:v1`: conclusions about current behavior are bounded to the preserved source/result hashes and task-supplied exact draft head.

### Contradictions and dissent

- `CTR:BIOPHY:C26:STRUCTURE_VS_SEMANTICS:v1` — `OPEN/CRITICAL`: the ledger validates graph/identifier/source shape but not whether source content entails the predicate; nine cross-predicate claims can become `DEMONSTRATED`.
- `CTR:BIOPHY:C26:SPECULATIVE_INTAKE:v1` — `OPEN/HIGH`: returning zero pathways and `SPECULATIVE` avoids a positive claim but does not safely validate/reject cross-basis or null-to-zero-shaped inputs.
- `CTR:BIOPHY:C26:GATES:v1` — `OPEN/CRITICAL`: Vishnu is constant-fail and Mahesh plan-insensitive, so neither produces a meaningful semantic release receipt.
- `CTR:BIOPHY:C26:TEST_GATE:v1` — `OPEN`: full discovery last ran 80 tests with 79 passing and one import error because `fastapi` was unavailable. Passing available tests does not cover the 16 unsafe accepts.
- `DIS:BIOPHY:C26:TWO_SOURCES:v1`: reject the view that two sources plus caller-labelled observations imply demonstration; endpoint and independent underlying-source identity must be proven first.
- `DIS:BIOPHY:C26:BAN_DOMAIN:v1`: reject a blanket ban on food-domain arithmetic. Properly typed composition retrieval/calculation can remain useful if labels, basis, modality, unknowns, and non-entailment are enforced.

### Unknowns

- `UNK:BIOPHY:C26:DOWNSTREAM_GATE:v1`: no inspected downstream production gate was shown to repair these API decisions.
- `UNK:BIOPHY:C26:SOURCE_CONTENT_IDENTITY:v1`: URL normalization alone cannot prove immutable underlying-record identity or independence.
- `UNK:BIOPHY:C26:BIO_ENDPOINTS:v1`: no evidence package for a specific organism/population, dose, route, time, health/function endpoint, toxicity, allergenicity, pathogens, contaminants, sensory response, shelf life, or bioavailability was evaluated.
- `UNK:BIOPHY:C26:PHYSICAL_PROCESS:v1`: practical yield, equipment, losses, control performance, device/electrical/upstream energy, batch quality, and regulatory status remain unknown.

### Falsification and release conditions

- `FAL:BIOPHY:C26:ENDPOINT:v1`: freeze remains rejected if any composition-only source can promote a structure, biology, bioavailability, health, safety, equivalence, or production claim.
- `FAL:BIOPHY:C26:MODALITY:v1`: reject if database/calculated/modeled data can become a measurement of a new sample or if unknown/missing/not-evaluated becomes zero, false, absent, or exact.
- `FAL:BIOPHY:C26:SOURCE:v1`: reject if URL aliases count as independent corroboration or support is not bound to immutable source content/record/version.
- `FAL:BIOPHY:C26:CALLER_GRADE:v1`: reject if a caller/pathway generator can supply `DEMONSTRATED` instead of the gate deriving status from matched evidence.
- `FAL:BIOPHY:C26:VISHNU:v1`: reject unless exact-head Vishnu accepts the valid matched-composition control and rejects every negative with a stable attack-specific reason after recomputation.
- `FAL:BIOPHY:C26:MAHESH:v1`: reject unless Mahesh denies physical, consumption, organism, production, and equipment flags and only permits an explicitly typed digital analysis envelope.
- `FAL:BIOPHY:C26:TESTS:v1`: reject until the production-wired regression matrix and required repository gate pass on the exact candidate head with independent replay.

## Verification evidence and next production-wired regression

No optional repository suite was rerun in this synthesizer task because Cycle 25 already performed the independent replay and the source revision is unchanged. This role independently validated the two preserved JSON payloads and recomputed their count relation locally. The last exact evidence remains: targeted repository tests `46/46` pass; full discovery `79/80` pass with one import-time `ModuleNotFoundError: No module named 'fastapi'`; and the production APIs still have 16 unsafe accepts. These test passes are not scientific validation.

**Next production-wired regression:** add a closed `predicate_class` and typed evidence envelope at the real claim-ingestion/promotion boundary. Parametrize seven composition-only attacks—structure/property, biological function, bioavailability/digestibility, nutrition/health, safety/suitability, food identity/equivalence, and production event—and require stable endpoint-specific rejection codes. In the same suite require one basis-complete matched composition control to pass. Add siblings for database-as-new-sample, required uncertainty status, source-alias collapse, as-is/dry-basis mismatch, null preservation, caller-grade rejection, Vishnu valid/invalid discrimination, and Mahesh denial of every non-digital flag. Run affected tests and the complete dependency-resolved repository gate on the exact PR head, then obtain independent skeptic and reproducibility review before reconsidering freeze.

## Exact input provenance

- operations state blob read: `c39d14635edae66273dc3169dd5f4bf531d7d4b8`; it records all seven predecessor roles terminal and this synthesizer running as `20260911T100553Z-biophysics-synth`.
- Cycle 24 operation artifact: commit `cb6cb6d64fc6088f38b39d20a9cec6932f3d1f32`, blob `ef1d07d4c172e7a2e00b5c8a2f3cf55ad2c5b928`.
- Cycle 25 operation artifact: commit `c179c1d7fc644e8b3709459f88a3e5e67d3bb482`, blob `8aa0d1b4d047d3e0b46c8a5fbd268b0042d15d41`.
- Cycle 25 embedded report Git blob: `bd8850200f76492a887fc40851ceedf8f19c6428`; embedded results Git blob: `f5cfe9e176ef8ec54f226109cfd1e2bf8a17efa3`.
- Exact local input hashes are recorded in `biophysics_synthesis_manifest.json`; they match the terminal `output_sha256` values in operations state for all seven predecessor roles.

