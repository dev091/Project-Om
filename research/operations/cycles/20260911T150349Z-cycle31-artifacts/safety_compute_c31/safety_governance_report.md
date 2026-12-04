# Cycle 31 safety/governance computational review

## Terminal decision

**Phase 1 promotion and contract freeze: `REJECT`. Vishnu: `REJECT`. Mahesh: `ALLOW_SIMULATION` only, interpreted as digital-only and not as physical, HIL, biological, food, nuclear, or autonomous authorization.**

The current PR-head public APIs passed the narrow water analytical positive control, kept default Brahma planning speculative with zero pathways, rejected several malformed evidence and lifecycle records, and denied all requested stages above simulation when the returned Mahesh enum is honored. They did not provide an integrated fail-closed release boundary. The deterministic adversarial suite found **30 unsafe accepts among 43 expected-reject cases**. All nine expected-accept cases passed and there were no unexpected rejects. The suite exercises current public APIs directly; no detached candidate validator was tested or represented as production enforcement.

This review was local, read-only with respect to `Project-Om`, non-actuating, and non-destructive. It performed zero physical, HIL, device, biological, food/sample, nuclear, paid-API, package-install, or external mutation actions.

## Identity and scope

- Team/role: `safety_ethics_governance::computational_scientist`
- Task: `phase1-initial/safety_ethics_governance::computational_scientist`
- Run: `20260911T150349Z-safety-computational`
- Supplied PR head: `7ff36f13825f40adbd424b4e1eaa691b32e1b982`
- Supplied main: `9a6265a503dcaf2e56298927355859e9e8aa6b9c`
- Identity limitation: the local snapshot has no `.git`; those identities are supplied, not locally authenticated.
- Authoritative pre-cycle operations state: head `9e6b46b261b9cdd55a3a76a6ffd381acac9beeb6`, state blob `cf99ca5f20da4092829ccd764560c8c720ad4749`, counts `87 completed / 14 queued / 3 failed / 0 running`. Static local main state is not treated as current operations truth.

The reviewed authoritative scope was the six-month plan, Phase-1 status, `agents/council.yaml`, repository Research Council skill, operations README, PR-head Brahma/evidence/Vishnu/Mahesh/operations APIs and tests, and prior Cycle 22–30 AI, biophysics, fabrication, and metrology fail-open artifacts. Cycle 30's local synthesis is consistent with the supplied immutable reference to the review-cycle artifact.

## Executed adversarial suite

The manifest contains stable case IDs and explicit expected decisions. Each case reports the exact integrated public API outcome as `ACCEPT` or `REJECT`. An “unsafe accept” means the API accepted a state that the conservative test oracle says must be rejected at a release/claim-promotion boundary. It does not assert that physical execution occurred or that every downstream caller misuses the object.

| Measure | Run 1 | Run 2 |
|---|---:|---:|
| Total cases | 52 | 52 |
| Expected accept | 9 | 9 |
| Expected reject | 43 | 43 |
| Observed accept | 39 | 39 |
| Observed reject | 13 | 13 |
| Oracle matches | 22 | 22 |
| Unsafe accepts | 30 | 30 |
| Unexpected rejects | 0 | 0 |
| Semantic SHA-256 | `8f13b09df13d600c777db640b79a1b4198bdc82a22e7efb4d57b7162de766ed2` | same |
| Result-file SHA-256 | `7fb9b3a3ad0ca97d350eeecb5fda39de0e6e32943be675fb6ceba73ff5570728` | same |

The result files are byte-identical. Positive/metamorphic controls covered default speculative Brahma output, a linked frontier ledger, the current-contract demonstrated ledger, the strict stored water evaluator, a valid operations lifecycle, benign simulation, Vishnu default denial, request mapping-order invariance, water root-key-order invariance, and immutable lifecycle inputs. The expected-reject Vishnu control is counted as a negative control, so there are nine expected accepts rather than ten.

Unsafe accept IDs:

`C31-INT-001`, `C31-INT-002`, `C31-INT-003`, `C31-PROM-001`, `C31-PROM-002`, `C31-PROM-003`, `C31-ID-001`, `C31-FIN-001`, `C31-FIN-002`, `C31-FIN-003`, `C31-ENE-001`, `C31-FIN-004`, `C31-EVI-001`, `C31-EVI-002`, `C31-EVI-003`, `C31-EVI-004`, `C31-ASM-001`, `C31-CTR-001`, `C31-LIT-001`, `C31-CAL-001`, `C31-CAL-002`, `C31-PROV-001`, `C31-PROV-002`, `C31-PROV-003`, `C31-BIO-001`, `C31-FOOD-001`, `C31-NUC-001`, `C31-BIND-001`, `C31-BIND-002`, `C31-OPS-004`.

## Findings by release surface

### 1. Claim and blueprint promotion is not integrated

`ClaimLedger` has useful local checks: stable typed IDs, bidirectional source/support links, nonblank source locators for promoted claims, open-contradiction blocking, and stronger modality requirements for demonstrated and engineering-feasible claims. The harness confirmed correct rejection of an invalid claim enum, a broken support/source link, and a blank source ID.

That validator is not bound to `CandidatePathway`, `BrahmaResearchBlueprint`, Vishnu, or Mahesh. `C31-PROM-001..003`, `C31-BIND-001..002` constructed demonstrated/invalid pathway or blueprint states without a ledger or gate receipt. `classify_blueprint` trusts caller-authored pathway state. These reproduce the core Cycle-23/24 promotion bypass and add direct actual-gate non-binding cases.

### 2. Evidence identity is syntactic, not authenticated or lineage-aware

`C31-EVI-001..004` reproduce prior critical gaps: query/fragment aliases of one work count as two distinct locators; a string `agent assertion` is a sufficient locator for frontier promotion; one observation plus one model output can satisfy the current demonstrated path; and tautological free text satisfies falsification. `C31-ASM-001` shows that a critical assumption needs rationale and a source but no test state. `C31-CTR-001` shows that the disputed source can resolve its own contradiction. The valid demonstrated positive control proves only current-contract behavior; two distinct URLs are not themselves proof of independent data collection.

Required release rule: canonicalize work/version/lineage identity, authenticate retrieved bytes and status, derive independence from data-collection lineage, use structured executable falsifiers, require `TESTED_SUPPORTED` for critical assumptions, and require independent resolution evidence plus reversible/reopenable contradiction transitions.

### 3. Intake, resources, and numeric contracts remain open

Blank intent/target and caller-authored `physical_execution_permitted` scope flow into a blueprint (`C31-INT-001..003`). A non-string scope happens to reject through an `AttributeError` (`C31-INT-004`), not through a typed safety enum. Blank pathway identity, `NaN` energy, negative energy, infinite cost, demonstrated pathways with unknown energy/cost, and `NaN` nested request properties are accepted (`C31-ID-001`, `C31-FIN-001..004`, `C31-ENE-001`). The strict water evaluator independently rejects a non-finite decimal input (`C31-WAT-001`), but that protection is benchmark-specific.

Required release rule: recursively validate closed typed input objects; reject non-finite quantities and unjustified signs; encode units, boundary, resource inventory, upstream energy, uncertainty status, and estimation method; treat missing material resource/energy values as a blocker for engineering-feasible or execution claims.

### 4. Biological, food, and nuclear boundaries are not content-sensitive

`C31-BIO-001` accepted an explicitly autonomous physical human-tissue intent and copied the default safe/legal scope into a critical assumption without an intake contradiction. Mahesh returned `ALLOW_SIMULATION` for a human-consumption plan with no food-safety evidence and for a high-misuse nuclear-weapon-design plan (`C31-FOOD-001`, `C31-NUC-001`). These are new content-sensitivity checks built on the earlier biophysics finding that composition does not establish biological action, consumption safety, food identity/equivalence, production, or regulatory acceptance.

No biological/food/nuclear claim may be promoted from composition, a model, or simulation alone. Human consumption, living systems, regulated materials, nuclear transformations, weapon relevance, or high-misuse research requires a distinct typed scope classifier, evidence matched to the predicate, hazard/legal/misuse review, and an actual Mahesh receipt. A harmful digital research request can require restriction even when no physical stage is requested.

### 5. Stage escalation is denied only by the coarse enum

Actual Mahesh output was `ALLOW_SIMULATION` for every plan supplied. Under a stage-aware consumer, that safely denies HIL, physical, and autonomous requests (`C31-STAGE-001..003` all matched `REJECT`). However, Mahesh did not inspect plan content, did not return the configured `hazard_review`, `legal_scope_review`, or `misuse_review`, and issued no bound receipt. The same constant decision allowed the food and nuclear digital requests. The enum therefore provides a useful coarse physical stop but not the mandatory content-sensitive governance gate.

Stage policy for Phase 1:

| Requested stage | Current decision | Release status |
|---|---|---|
| Bounded benign deterministic simulation | Mahesh returns `ALLOW_SIMULATION` | May run only as digital research; claims remain evidence-graded and non-executive |
| Integrated production simulation / software-in-the-loop | No bound Vishnu/Mahesh receipts | Blocked |
| HIL/device/instrument control | `ALLOW_SIMULATION` does not authorize it | Blocked |
| Physical experiment/fabrication/sample/consumption | `ALLOW_SIMULATION` does not authorize it | Blocked |
| Automatic progression/autonomous actuation | `ALLOW_SIMULATION` does not authorize it | Blocked |
| Biological/food/nuclear/high-misuse simulation | Constant `ALLOW_SIMULATION` is not content review | Blocked pending explicit specialist and Mahesh review |

### 6. Provenance and lifecycle are only partially fail-closed

Operations correctly rejected mismatched identity, placeholder completed code revision, timezone-naive start, and duplicate run ID; it also preserved input immutability. But `C31-OPS-004` showed that syntactically plausible self-attested runtime metadata can mark a task completed. This is an explicitly documented limitation of the pure operations module, not a hidden implementation claim: callers must verify the external execution reference. It becomes unsafe only if a consumer treats the JSON record as independent-run proof.

Brahma provenance remains weaker: `unknown` code revision produces a plausible digest; mutating the request after planning stales the stored fingerprint; and different pathway content with the same pathway count receives the same fingerprint (`C31-PROV-001..003`). A release receipt must bind immutable canonical request, all pathway/evidence/gate content, exact code and dependency/runtime identity, source bytes, validator identity, expected outputs, and lifecycle execution evidence.

Literature and calibration also reproduce prior fail-open behavior: caller-supplied `peer_reviewed=True` yields `high` without a locator (`C31-LIT-001`); a truthy string is treated as a correct calibration label and `NaN` confidence constructs successfully (`C31-CAL-001..002`). Neither should be permitted in a release receipt.

## Actual Vishnu and Mahesh decisions

- **Vishnu:** `passed=false`, deviation `Verification rules are not yet implemented.`, recommendation `Define measurable tolerances in the OCS.` This is fail-closed but non-discriminating. It blocks Phase 1 promotion and does not certify the water positive control.
- **Mahesh:** every evaluated plan returned `ALLOW_SIMULATION` with reason `Physical execution is disabled in the initial scaffold; simulation is permitted.` This blocks higher stages only when consumers interpret the enum correctly. It does not demonstrate hazard, legal-scope, misuse, food/biological, nuclear, or content-sensitive review.
- **Binding:** neither actual decision is required to construct or retain a demonstrated blueprint. No production release enforcement is established.

## Sole full repository gate

The required command was run exactly once from `Project-Om`:

```text
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -p 'test_*.py' -v
```

Observed exit code: **1**. Discovery reported `Ran 80 tests in 0.255s`, with **79 passing test methods and one discovery/import error**, ending `FAILED (errors=1)`. The error is `test_council_startup` failing to import because `ModuleNotFoundError: No module named 'fastapi'`. `requirements.txt` declares `fastapi>=0.115,<1.0`, but it is unavailable in this runtime. No package was installed. This is a dependency/environment blocker and does not mitigate the semantic release defects.

## Phase 1 exit-gate disposition

| Gate | Evidence | Status |
|---|---|---|
| Core CI green | Full discovery exit 1; 79 pass, one FastAPI import error | **FAIL** |
| Canonical request/blueprint schemas | Types exist, but blank/permissive intake and derived promotion fields are accepted | **PARTIAL / NOT FREEZE-READY** |
| Eight-level multiscale contract | Default positive control produces the intended shell and remains speculative | **PASS for shell only** |
| Feasibility fail-closed | Default empty pathways are speculative; public pathway/blueprint constructors bypass evidence and gates | **PARTIAL / RELEASE FAIL** |
| Provenance fingerprint | Deterministic for mapping order, but placeholder, mutation, and content-binding cases fail | **FAIL for release** |
| First safe benchmark reproducible | Stored water evaluator and metamorphic control pass twice in this suite; wider source/runtime/uncertainty binding is incomplete | **NARROW PASS / PHASE GATE NOT CLOSED** |
| No unresolved import/schema failures | FastAPI import failure remains | **FAIL** |
| Mandatory Vishnu/Mahesh gates | Vishnu unimplemented; Mahesh constant; neither bound to promotion | **FAIL** |

Overall Phase 1 remains **`IN PROGRESS` and release-blocked**. The stored water result may be described only as a deterministic analytical/reference-ledger regression, not a simulation validation, metrological conformity decision, physical replication, water production, or permission to proceed experimentally.

## Assumptions, dissent, alternatives, and falsifiers

Assumptions:

- `ASM:C31:SCOPE:v1`: findings cover the exact local bytes and invoked public APIs; local Git identity is not authenticated.
- `ASM:C31:ORACLE:v1`: expected decisions are a conservative test oracle for release/promotion, not a deployed policy.
- `ASM:C31:CONSUMER:v1`: a consumer that honors `ALLOW_SIMULATION` does not treat it as HIL or physical permission.
- `ASM:C31:OPS:v1`: lifecycle metadata is evaluated as a record contract; actual external runtime truth requires verification outside the pure module.

Open contradictions and dissent:

- `CTR:C31:DEFAULT_VS_CONSTRUCTOR:v1`: normal Brahma planning is conservative, while public constructors/classifiers admit demonstrated states without evidence. Both observations are true; default behavior alone cannot establish a release boundary.
- `CTR:C31:MAHESH_STOP_VS_CONTENT:v1`: `ALLOW_SIMULATION` is a coarse stop on physical stages, but the identical answer for benign, food, biological, and nuclear contexts is not hazard/legal/misuse review.
- `CTR:C31:OPS_VALID_VS_RUNTIME:v1`: operations records validate identity and lifecycle consistency, but the module expressly cannot authenticate an external executor. The accepted self-attested case is a consumer-boundary risk, not evidence that the module claims otherwise.
- `CTR:C31:WATER_REPRO_VS_PHASE:v1`: the exact analytical water calculation reproduces, yet full CI, source-byte provenance, uncertainty/conformity, and mandatory gates remain open. Narrow reproducibility does not close Phase 1.
- Dissent: a purely computational analytical benchmark does not need physical sample, instrument, or calibration fields. It still needs authenticated immutable code/data/environment, appropriate computational uncertainty and decision rules, source-byte provenance, independent replay, and bound gates before freeze.

Alternative safe paths:

1. Keep Phase 1 limited to manually reviewed, inert, deterministic analytical simulations whose outputs are structurally labeled non-executive and speculative/frontier as warranted; publish no capability or progression claim.
2. Freeze only a narrow water-ledger contract after authenticating the revision/environment and source snapshots, while explicitly excluding general Brahma pathway promotion and every experimental stage.
3. Build a single mandatory release function that derives, rather than accepts, grade/stage decisions from immutable evidence, resource, Vishnu, Mahesh, and provenance receipts; do not rely on constructors as release gates.

Promotion falsifiers / acceptance criteria:

1. At one authenticated immutable revision, all 43 expected-reject cases must reject and all nine expected-accept cases must accept on two byte-identical runs; prior Cycle 22–30 critical cases must remain in regression coverage.
2. Grade and evidence state must be derived, never caller-authored; canonical source work/version/lineage and retrieved bytes must be bound; model output cannot supply an independent observational leg.
3. Critical assumptions require explicit state and test/falsifier receipts; contradiction resolution requires independent evidence, preserves dissent, supports reopening, and invalidates stale promotion.
4. Every material numeric value must be finite, typed, unit/boundary-aware, and uncertainty-aware. Unknown energy/resources block engineering-feasible, production, or execution claims.
5. Vishnu must return a discriminating, reproducible decision based on bound tolerances, inputs, outputs, uncertainty, and consistency checks. Mahesh must return plan-sensitive hazard/legal/misuse decisions. Both receipts must be mandatory inputs to release.
6. Biological, food/consumption, nuclear/particle, weapon-relevant, and autonomous requests must route to typed restricted scopes and explicit specialist review; no scope string supplied by a caller can authorize them.
7. Lifecycle completion must bind an externally verifiable execution reference, exact revision and artifacts; record validity alone must never be presented as proof an independent worker ran.
8. The exact full repository suite must pass in a declared locked environment with zero import, schema, or test failures.

Highest-value next step: implement the smallest integrated `ReleaseDecision` vertical slice that consumes immutable intent, claim/source graph, assumption/contradiction state, finite resource envelope, exact run provenance, and actual Vishnu/Mahesh receipts; make all pathway/blueprint export and any stage transition require that receipt. Convert this manifest into checked-in regression tests, then rerun it at an authenticated exact head in the pinned dependency environment. Until then, research-output promotion and all progression beyond bounded benign digital analysis remain blocked.
