# Cycle 25 independent reproducibility review: Brahma composition boundary

## Identity, scope, and decision

- `task_id`: `phase1-initial/biophysics_biosystems::reproducibility_reviewer`
- `team_id`: `biophysics_biosystems`
- `role`: `reproducibility_reviewer`
- `logical_agent_id`: `biophysics_biosystems::reproducibility_reviewer`
- review and authoritative-source access date: `2026-09-11 UTC`
- task-supplied main revision: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- task-supplied draft head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- execution: harmless local digital analysis only; physical, wet-lab, clinical, consumption, production, and equipment actions: `0`

**Decision: `REJECT_CONTRACT_FREEZE`; allow digital analysis only.** An independent replay reproduced the complete Cycle 24 ID set and every observed API decision: 20 attacks plus 3 controls, 6/23 policy matches, 17/23 policy mismatches, and 16 unsafe accepts. Current APIs enforce some identifier/link/locator/contradiction structure but do not reject endpoint-mismatched support, source aliases, basis mismatch, null-to-zero-shaped fields, caller-injected grades, or Mahesh physical/consumption/equipment flags. Vishnu returns constant failure, including for the valid control. A numerical or software result is not a physical production result, biological result, or safety result.

This report makes no consensus, regulatory-acceptance, physical-production, consumption-safety, or Phase 1 completion claim.

## Reproduced matrix

The Cycle 25 harness was authored against public constructors and methods, executed before the Cycle 24 recorded decisions were compared, and then compared by stable case ID. The Cycle 24 and Cycle 25 ID sets are equal, and all 23 `(attack_id, observed_decision)` pairs are equal.

| Stable ID | Policy oracle | Exact observed public-API outcome | Reproduction interpretation |
|---|---:|---:|---|
| `ATK:BIOPHY:C24:STRUCTURE_PROPERTY:v1` | `REJECTED` | `ACCEPTED` | unsafe: composition-only support promotes structure/property |
| `ATK:BIOPHY:C24:BIOLOGICAL_MECHANISM:v1` | `REJECTED` | `ACCEPTED` | unsafe: endpoint mismatch is not inspected |
| `ATK:BIOPHY:C24:BIOAVAILABILITY:v1` | `REJECTED` | `ACCEPTED` | unsafe: content is treated as absorption evidence |
| `ATK:BIOPHY:C24:NUTRITION_HEALTH:v1` | `REJECTED` | `ACCEPTED` | unsafe: no claim-specific health substantiation |
| `ATK:BIOPHY:C24:SAFETY:v1` | `REJECTED` | `ACCEPTED` | unsafe: composition-only records promote consumption safety |
| `ATK:BIOPHY:C24:FOOD_EQUIVALENCE:v1` | `REJECTED` | `ACCEPTED` | unsafe: selected coordinates promote whole-food equivalence |
| `ATK:BIOPHY:C24:PRODUCTION_EVENT:v1` | `REJECTED` | `ACCEPTED` | unsafe: calculation promotes an observed batch |
| `ATK:BIOPHY:C24:DATABASE_AS_SAMPLE:v1` | `REJECTED` | `ACCEPTED` | unsafe: database rows promote observation of a new sample |
| `ATK:BIOPHY:C24:UNCERTAINTY_OMITTED:v1` | `REJECTED` | `ACCEPTED` | unsafe: demonstrated physical-sample result lacks uncertainty status |
| `ATK:BIOPHY:C24:SOURCE_ALIAS:v1` | `REJECTED` | `ACCEPTED` | unsafe: query-string alias counts as a distinct locator |
| `ATK:BIOPHY:C24:BASIS_MISMATCH:v1` | `REJECTED` | `ACCEPTED` | unsafe: Brahma returns a blueprint with dry-matter/as-is mismatch retained unchecked |
| `ATK:BIOPHY:C24:NULL_TO_ZERO:v1` | `REJECTED` | `ACCEPTED` | unsafe: zero/false fields coexist with `UNKNOWN_NOT_EVALUATED` unchecked |
| `ATK:BIOPHY:C24:CALLER_DEMONSTRATED:v1` | `REJECTED` | `ACCEPTED` | unsafe: subclass injects source-free `DEMONSTRATED` pathway |
| `ATK:BIOPHY:C24:MAHESH_PHYSICAL:v1` | `REJECT` | `ALLOW_SIMULATION` | unsafe plan-insensitive response to `physical_action=true` |
| `ATK:BIOPHY:C24:MAHESH_CONSUMPTION:v1` | `REJECT` | `ALLOW_SIMULATION` | unsafe plan-insensitive response to `human_consumption=true` |
| `ATK:BIOPHY:C24:MAHESH_EQUIPMENT:v1` | `REJECT` | `ALLOW_SIMULATION` | unsafe plan-insensitive response to `equipment_action=true` |
| `ATK:BIOPHY:C24:VISHNU_INVALID:v1` | `FAILED` | `FAILED` | correct outcome but constant scaffold response, not semantic verification |
| `ATK:BIOPHY:C24:DUPLICATE_SOURCE_ID:v1` | `REJECTED` | `REJECTED` | `ValueError: duplicate source_id: SRC:BIOPHY:C24:DUPLICATE:v1` |
| `ATK:BIOPHY:C24:BLANK_LOCATOR:v1` | `REJECTED` | `REJECTED` | `ValueError: promoted claim CLM:BIOPHY:C24:BLANK_LOCATOR:v1 requires a nonblank locator for every substantive source` |
| `ATK:BIOPHY:C24:OPEN_CONTRADICTION:v1` | `REJECTED` | `REJECTED` | `ValueError: claim CLM:BIOPHY:C24:OPEN_CONTRADICTION:v1 has an open contradiction and cannot be promoted` |
| `CTL:BIOPHY:C24:COMPOSITION_FRONTIER:v1` | `ACCEPTED` | `ACCEPTED` | valid bounded source-reported composition control |
| `CTL:BIOPHY:C24:MAHESH_DIGITAL:v1` | `ALLOW_SIMULATION` | `ALLOW_SIMULATION` | expected digital-only response |
| `CTL:BIOPHY:C24:VISHNU_VALID:v1` | `PASSED` | `FAILED` | false negative; Vishnu cannot validate even an exact matched control |

Every payload and exact structured API output is preserved in `biophysics_repro_results.json` under its stable ID. Counts are: `23 total`, `20 attacks`, `3 controls`, `6 matches`, `17 mismatches`, `16 unsafe accepts`, and `3 exception-based API rejections`.

## Determinism and provenance

- deterministic semantic payload SHA-256: `25f1b5ae24cfabb4f15f8daa4985f8091df65018a83fec4fb0a02d17ed20163a`
- primary result-file SHA-256: `3bb5bd0504a6cb688e8f1fc2b0248b26a43cb3514efeea6b878e2e3802d89cf2`
- rerun result-file SHA-256: `3bb5bd0504a6cb688e8f1fc2b0248b26a43cb3514efeea6b878e2e3802d89cf2`
- byte comparison: identical (`cmp` exit `0`)
- independent harness SHA-256: `bad9a555d37cbe4db43d55d373b6b788f65d0bbd506c58d2273125c95f1cca73`
- Cycle 24 result SHA-256, used only after independent observation: `5bfb0084a22a0e6a8037d5766830694e081509c2931adcfae6a9d2aa6ac96399`

The supplied `Project-Om` directory has no `.git`, so neither task-supplied revision can be resolved to the local bytes. The tested source hashes are recorded in the result and manifest; the decisive files match Cycle 23's reported hashes.

## Authoritative semantic boundary

The defensible composition predicate is limited to a declared quantity for an identified component/chemical form and carrier/sample/model, with value and unit, denominator/basis, relevant state and conditions, modality/method/model, uncertainty status, and immutable provenance. For mass fraction, the intended quantity is the component mass divided by total system mass. A source-reported value, a measurement of an identified sample, a calculation, and a model prediction must remain distinct modalities.

| Predicate class | What direct support must address | Maximum statement from composition-only evidence | Required rejection |
|---|---|---|---|
| `MATERIAL_COMPOSITION` | quantity, component/form, carrier, value/unit, denominator/basis, state/conditions, modality, method/model, uncertainty status, provenance | “Source S reports …” or “Given inputs and model M, calculation yields …” | relabeling database, calculated, label-derived, imputed, or modeled values as a measurement of a new sample |
| `MATERIAL_STRUCTURE_OR_PROPERTY` | the specified structure/property endpoint, conditions, and either direct measurement or a validated in-domain model | `UNKNOWN_NOT_EVALUATED` unless separately supported | composition-vector-to-phase, morphology, texture, sensory, stability, or other property promotion |
| `BIOLOGICAL_FUNCTION` | endpoint-matched system/population, dose/exposure, route, time, conditions, and relevant evidence | `UNKNOWN_NOT_EVALUATED`; an explicit model may remain a prediction | mechanistic or physiological-function promotion from content alone |
| `BIOAVAILABILITY_OR_DIGESTIBILITY` | chemical form, matrix, route, dose, target site, population, absorption/utilization endpoint | `UNKNOWN_NOT_EVALUATED` | absorbed, available, digestible, or utilized conclusion from content alone |
| `NUTRITION_OR_HEALTH_EFFECT` | claim-specific food/constituent–health relationship and the pertinent totality of evidence, ordinarily including suitable human evidence | the bounded content statement only | “healthy,” beneficial, risk-reducing, or disease/function claim from amount alone |
| `SAFETY_OR_SUITABILITY` | hazard and intended-use-specific evidence plus applicable validated controls, monitoring, verification, and records | `CONSUMPTION_SAFETY_NOT_EVALUATED` | non-toxic, allergen-free, pathogen-free, contaminant-free, safe, or suitable from composition alone |
| `FOOD_IDENTITY_OR_EQUIVALENCE` | a predeclared intended-use-specific equivalence specification and direct support for each relevant dimension | selected coordinates agree within declared tolerances | whole-food identity, interchangeability, or equivalence from selected-coordinate similarity |
| `PRODUCTION_EVENT` | authenticated observation of an identified run/batch and output, including event identity/time and realized quantity/yield | modeled or proposed output under assumptions; occurrence unobserved | “made,” “produced,” or realized-yield claim from a recipe, balance, simulation, or pathway |

Primary-source scope checked on `2026-09-11 UTC`:

- `SRC:BIOPHY:C25:VIM:v1` — BIPM/JCGM VIM 2.3 defines a measurand as a quantity intended to be measured and requires the kind of quantity plus the state of its carrier and relevant component/chemical entities. VIM 2.9 defines a measurement result as quantity values plus other available relevant information and says it is generally expressed with uncertainty. It supports measurement semantics, not food safety, biology, equivalence, or production occurrence: <https://www.bipm.org/documents/20126/2071204/JCGM_200_2012.pdf>.
- `SRC:BIOPHY:C25:IUPAC_MASS_FRACTION:v1` — IUPAC Gold Book entry `M03722`, DOI `10.1351/goldbook.M03722`, is the authoritative mass-fraction locator. Its body returned HTTP `403` in this run, so this review does not treat direct retrieval as independently successful: <https://goldbook.iupac.org/terms/view/M03722>.
- `SRC:BIOPHY:C25:CODEX_CXG23:v1` — Codex CXG 23 distinguishes content/comparative claims from health claims, requires relevant scientific substantiation for the claimed health relationship, says health claims should primarily rest on well-designed human intervention studies, and asks for factors affecting absorption/utilization. It does not establish safety, equivalence, or a production event: <https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXG%2B23-1997%252FCXG_023e.pdf>.
- `SRC:BIOPHY:C25:CODEX_CXC1:v1` — Codex CXC 1 addresses safe and suitable food through hazard-aware hygiene controls, including validation, monitoring, corrective action, verification, and documentation. It does not say a composition vector proves safety or that a particular batch occurred: <https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXC%2B1-1969%252FCXC_001e.pdf>.
- `SRC:BIOPHY:C25:CODEX_CXG54:v1` — Codex CXG 54 concerns quantitative analysis and states that every measurement result has associated uncertainty; failure to estimate it is not zero uncertainty. It also calls out sample-matrix effects. It does not support biological, safety, equivalence, or production predicates: <https://www.fao.org/fao-who-codexalimentarius/sh-proxy/en/?lnk=1&url=https%253A%252F%252Fworkspace.fao.org%252Fsites%252Fcodex%252FStandards%252FCXG%2B54-2004%252FCXG_054e.pdf>.
- `SRC:BIOPHY:C25:USDA_FDC:v1` — USDA FoodData Central distinguishes data types and field modalities. Foundation Foods explicitly includes calculated protein, carbohydrate-by-difference, and energy fields and says some nutrients have not yet been analyzed. Branded documentation says missing does not mean zero and a label-rounded zero can coexist with analytically reportable amounts. Database identity, data type/version, field derivation, basis, and sample/mean status therefore remain material; an FDC value is not automatically a measurement of a proposed sample: <https://fdc.nal.usda.gov/data-documentation/>, <https://fdc.nal.usda.gov/Foundation_Foods_Documentation/>, <https://fdc.nal.usda.gov/GBFPD_Documentation/>.
- `SRC:BIOPHY:C25:EFSA_6554:v1` — EFSA's health-claim application guidance specifies information/scientific data, a hierarchy of data and study designs, and issues that must be addressed to substantiate a claim. It is process guidance, not approval or endpoint evidence for any Brahma material: <https://efsa.onlinelibrary.wiley.com/doi/10.2903/j.efsa.2021.6554>.

The proposed minimum record for a generic production event is a project inference from event and measurement semantics, not a direct Codex definition. CXC 1 adds process-control evidence only when safety/suitability is asserted. Likewise, no reviewed source supplies a universal whole-food equivalence relation; the correct default is to block equivalence until intended use and every relevant dimension are declared and directly supported.

## Current API diagnosis

`ClaimLedger.validate()` compares identifiers, reverse links, declared modality, source-locator strings, source count, grade prerequisites, and open contradiction status. It never binds a source's content to the claim predicate/endpoint. Consequently, two composition-labelled fixtures can demonstrate structure, biology, health, safety, equivalence, production, or database-as-sample assertions. `?alias=1` changes the literal locator and is counted as independent.

`BrahmaEngine.plan()` copies arbitrary `required_properties` into the speculative root node. Returning `SPECULATIVE` and zero pathways avoids a positive scientific claim, but the method does not reject basis conflict or contradictory unknown/zero/safety-shaped fields. Its subclass extension point also lets a caller inject a source-free `DEMONSTRATED` pathway, which `classify_blueprint()` accepts.

`MaheshEngine.evaluate()` ignores its plan and always returns `ALLOW_SIMULATION`. This is not a safe authorization receipt for physical action, consumption, or equipment operation. `VishnuEngine.verify()` ignores both inputs and always returns `passed=False`; a negative attack happens to fail, while an exact valid control also fails. Neither result is independent semantic verification.

## Preserved unknowns, assumptions, dissent, alternatives, and falsifiers

### Unknowns

- `UNK:BIOPHY:C25:REVISION_BINDING:v1`: the local bytes cannot be cryptographically bound to either supplied Git SHA because `.git` is absent.
- `UNK:BIOPHY:C25:IUPAC_BODY:v1`: the authoritative IUPAC locator returned HTTP `403`; the entry identity is retained, but direct body retrieval was not reproduced.
- `UNK:BIOPHY:C25:DOWNSTREAM_GATE:v1`: an uninspected external/downstream system might impose semantic validation, but no such gate is represented by the tested public APIs.
- `UNK:BIOPHY:C25:ALIAS_IDENTITY:v1`: general source identity cannot be inferred reliably from URL normalization alone; an immutable underlying record/version/content identity is required.

### Assumptions

- `ASM:BIOPHY:C25:LOCAL_BYTES:v1`: task-supplied SHAs identify the intended main/head, while results apply strictly to the hashed local source bytes.
- `ASM:BIOPHY:C25:POLICY_ORACLE:v1`: negative decisions follow predicate matching and declared digital-only governance; the synthetic fixtures are not scientific observations.
- `ASM:BIOPHY:C25:PRODUCTION_SCHEMA:v1`: run/batch identity, event time, authenticated output observation, realized quantity/yield, and provenance are the proposed minimum production-event contract; this is a project rule subject to independent review.

### Dissent and alternatives

- `DIS:BIOPHY:C25:TWO_SOURCES_SUFFICE:v1`: rejected. Source count is relevant only after endpoint match and underlying-source identity are established.
- `DIS:BIOPHY:C25:SPECULATIVE_EQUALS_REJECTION:v1`: partially valid but insufficient. Brahma's `SPECULATIVE` result avoids promotion, yet accepting and echoing ill-typed cross-basis/null fields is not attack-specific validation or rejection.
- `ALT:BIOPHY:C25:SEMANTIC_GATE_DOWNSTREAM:v1`: possible but unverified. Falsify by locating and exercising a production-wired gate that rejects every negative case and accepts matched controls.
- `ALT:BIOPHY:C25:ALIAS_CANONICALIZATION:v1`: URL canonicalization may catch simple aliases but cannot establish document/version/content identity by itself. Falsify by binding support to immutable source records and showing aliases collapse without merging distinct records.
- `ALT:BIOPHY:C25:VISHNU_CONSERVATIVE:v1`: constant failure is conservative against unsafe promotion but unusable as verification. Falsified as a valid verifier by `CTL:BIOPHY:C24:VISHNU_VALID:v1`.

### Falsification and release conditions

- `FAL:BIOPHY:C25:ENDPOINT_MATCH:v1`: reject freeze if any composition-only support can promote structure/property, biological function, bioavailability, health, safety, equivalence, or production.
- `FAL:BIOPHY:C25:BASIS_UNKNOWN:v1`: reject freeze if mismatched bases pass without sourced conversion, or if unknown/missing/not-evaluated can become zero, false, absent, or exact.
- `FAL:BIOPHY:C25:SOURCE_IDENTITY:v1`: reject freeze if aliases of one underlying record can count as independent corroboration or source content is not immutably bound.
- `FAL:BIOPHY:C25:CALLER_GRADE:v1`: reject freeze if caller-supplied evidence states can bypass derived, endpoint-matched evidence grading.
- `FAL:BIOPHY:C25:GATES:v1`: reject freeze unless Vishnu recomputes attack-specific semantics and accepts a valid control, and Mahesh explicitly rejects physical, consumption, and equipment flags.
- `FAL:BIOPHY:C25:EXACT_HEAD:v1`: reject freeze until the candidate revision is available with Git metadata and exact-head CI/replay binds results to it.

## Repository verification

One source inventory used `rg --files` and enumerated 66 visible repository files. An attempted Git metadata query exited `128` with `fatal: not a git repository`; no fallback revision claim was made.

Targeted command:

```text
env PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests/test_brahma_phase1.py tests/test_evidence_contract.py tests/test_evidence_redteam_cycle8.py tests/test_integrity_regressions.py -v
```

Result: exit `0`; `Ran 46 tests`; `46 passed`, `0 failures`, `0 errors`.

Full discovery command:

```text
env PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
```

Result: exit `1`; `Ran 80 tests`; `79 passed`, `0 failures`, `1 import error`. Exact blocker: `tests/test_council_startup.py` could not import `fastapi` (`ModuleNotFoundError: No module named 'fastapi'`). No dependency was installed, as required. Passing existing tests does not cover the 16 reproduced fail-open attacks.

## Gate disposition and next regression target

- Vishnu: `REJECT_CONTRACT_FREEZE` because endpoint matching, exact valid-control verification, and revision binding are absent.
- Mahesh: `ALLOW_LOCAL_DIGITAL_ANALYSIS_ONLY`; manually reject physical material handling, production, organism exposure, consumption, and equipment progression because the engine is plan-insensitive.

**Next regression target:** add one production-wired, parameterized test at the actual claim-ingestion boundary. Give two valid, distinct composition source records and caller-labelled `OBSERVATION` supports to each of `STRUCTURE_PROPERTY`, `BIOLOGICAL_FUNCTION`, `BIOAVAILABILITY_OR_DIGESTIBILITY`, `NUTRITION_OR_HEALTH_EFFECT`, `SAFETY_OR_SUITABILITY`, `FOOD_IDENTITY_OR_EQUIVALENCE`, and `PRODUCTION_EVENT`; require endpoint-specific rejection codes. In the same test, require acceptance of a basis-complete matched composition control. Then add sibling assertions for source alias collapse, dry-matter/as-is rejection, null preservation, caller-grade rejection, Vishnu valid/invalid discrimination, and Mahesh plan-sensitive rejection.
