# ORANGE-P01 — target specification and three pathway maps

**Status:** open. No pathway is selected. This package exists to make the
three routes comparable, not to pick one.

**Target:** a real, specified orange (*Citrus* × *sinensis*). Not an image, a
mesh, a plastic model, a coloured sphere, a flavour mixture or a recipe.
Intermediate outputs are useful; calling one of them "the orange" changes the
goal rather than reaching it.

Every quantitative claim below carries a grade. Arithmetic computed in this
repository is **Demonstrated**; published work not reproduced here is
**Engineering-feasible**; contested or unresolved is **Frontier**.

---

## 1. Target specification

The specification is what verification is measured against, so it is written
before any pathway. Values marked *(assumed)* are stated inputs, not
measurements of a particular fruit; they must be replaced by sourced values
before any acceptance test uses them.

### 1.1 Identity and state

| Field | Value | Note |
|---|---|---|
| Species | *Citrus* × *sinensis* | sweet orange |
| Cultivar | **undecided** | Valencia and Navel differ in segment count, seed presence and juice-sac morphology. **This must be fixed before the spec is testable.** |
| Ripeness | commercial maturity | defined by a stated °Brix : titratable-acid ratio, not by colour |

### 1.2 Bulk

| Property | Value | Grade |
|---|---|---|
| Mass | 150 g *(assumed)* | — |
| Shape | oblate spheroid | — |
| Water fraction | 0.87 *(assumed; reported range ≈0.85–0.88)* | Engineering-feasible |

### 1.3 Structure — the part that actually defines the target

From outside inward:

```
flavedo (coloured peel, contains oil glands)
  albedo (white pith)
    segments / carpels, bounded by septa
      juice sacs (juice vesicles) — multicellular outgrowths of the inner
                                    segment wall, each with its own wall
```

**The juice sac is the defining structure and the hard one.** It is not a
droplet of juice; it is a multicellular vesicle that *develops* as an
outgrowth from the segment's inner epidermis. Any route that produces correct
composition without this architecture has not produced the target.

Flavedo oil glands are a second such structure: discrete cavities, not a
surface coating.

### 1.4 Composition, texture, stability

Composition (sugars: sucrose/glucose/fructose; citric and ascorbic acid;
pectin; volatiles in the flavedo oil), texture, peel puncture resistance,
segment separation behaviour, and respiration/shelf stability all belong in
the spec with a stated verification method each. **Composition alone does not
define the target** and is the easiest thing to match while missing it.

### 1.5 Explicitly out of scope unless separately decided

- **Seeds and reproductive viability** — target-specific decisions, not
  automatic requirements.
- **Edibility** — never certified from appearance, composition match or
  calculation.
- **Exact biological clone**, and **perfect copy of unknown quantum states**.
  Atom-level understanding exists to expose mechanisms and constraints. The
  no-cloning theorem limits copying *arbitrary unknown* states; it is not a
  prohibition on building specified objects. *(Engineering-feasible —
  Wootters & Zurek 1982.)*

---

## 2. The scale constraint — computed here

Before comparing pathways, one number governs all three.

Atoms in the specified target, from the assumed mass and water fraction
(non-water approximated as CH₂O, which moves the total by <15%):

| | |
|---|---|
| Water | 130.5 g → 7.24 mol → 4.362 × 10²⁴ molecules |
| Atoms from water | 1.309 × 10²⁵ |
| Atoms, other | 2.347 × 10²⁴ |
| **Total** | **1.543 × 10²⁵ atoms** |

What that costs if atoms are placed **one at a time**:

| Placement rate | Time to finish |
|---|---|
| 1 per nanosecond (10⁹ s⁻¹) | **4.89 × 10⁸ years** |
| 1 THz (10¹² s⁻¹) | 4.89 × 10⁵ years |

| Deadline | Required serial rate |
|---|---|
| 1 day | 1.79 × 10²⁰ s⁻¹ |
| 1 year | 4.89 × 10¹⁷ s⁻¹ |
| 100 years | 4.89 × 10¹⁵ s⁻¹ |

*(**Demonstrated** — arithmetic, reproducible from the inputs above.)*

**This is not an impossibility result.** It is a statement about a
*mechanism*: **serial placement is not a route to a 150 g object.** Any
viable bottom-up pathway must be massively parallel or self-assembling.

That conclusion has a consequence worth stating plainly: **a citrus tree
already performs this assembly.** It organises ~10²⁵ atoms over months using
on the order of 10¹² cells running chemistry in parallel. So Map C's real
research question is not "how do we place an atom" — it is **"what governs
parallel self-assembly at scale"**, which is the same question Map B is
already asking from the other end.

---

## 3. Three pathway maps

No winner is selected. Each map records demonstrated steps, the assumption
that must hold to transfer them, what is unresolved, what control is needed,
and what would test it.

### Map A — controlled organisation of existing matter

| | |
|---|---|
| **Demonstrated** | Food chemistry reproduces the composition. Encapsulation and spherification produce fluid-filled vesicles. 3D food printing deposits structured multi-material solids. *(Engineering-feasible.)* |
| **Transfer assumption** | That correct composition plus printed structure equals the target. **This is the weakest assumption in the package** and §4 proposes the test for it. |
| **Unresolved** | Producing juice-sac wall architecture at its native length scale; segment and septum boundaries; discrete flavedo oil glands rather than a coating. |
| **Control needed** | Deposition with per-voxel composition at the length scale the spec requires. |
| **Resource estimate** | Not yet made. Requires the resolution figure from §4 first. |
| **Test** | §4. |

### Map B — citrus biological development

| | |
|---|---|
| **Demonstrated** | Citrus fruit develops naturally. Citrus tissue culture and somatic embryogenesis are established. *(Engineering-feasible.)* |
| **Transfer assumption** | That developmental control can be directed *ex planta* at fruit scale. **Untested at that scale.** |
| **Unresolved** | What regulates juice-sac initiation. |
| **Lead** | **Assili et al., 2026** (*Planta*) compared a juice-sac-forming Calabria citron against a juice-sac-lacking Yemenite citron across four developmental stages, with transcriptomic and metabolomic measurement. It yields **candidate regulatory and metabolic relationships**, not a protocol. *(Frontier.)* |
| **Limits to carry forward** | The transcriptomic analysis used **two replicates**. The material is **citron, not sweet orange** — transfer is an assumption, not a result. Both must travel with any conclusion drawn from it. |
| **Control needed** | Hormonal and nutrient environment; spatial boundary conditions. |
| **Test** | Deferred — see §4.2. |

### Map C — fundamental bottom-up assembly

| | |
|---|---|
| **Demonstrated** | DNA synthesis is routine. JCVI-syn3.0 is a genomically minimal cell (531 kb, 473 genes, **149 of unknown function**). Its **cytoplasm was not synthesised** — the genome was transplanted into an existing recipient cell. *(Engineering-feasible.)* |
| **Transfer assumption** | That molecular-scale assembly scales to 1.543 × 10²⁵ atoms. §2 shows serial placement does not. |
| **Unresolved** | Almost everything between a molecule and an organ. Naming it as one gap would be dishonest; it is many. |
| **Correction on record** | An earlier project note claimed *every solved rung was an information problem and every unsolved one a transport problem.* That is an unsupported generalisation — minimal-cell work shows genetic and physiological complexity neither label covers. **Discarded.** |
| **Not a prerequisite** | A de novo living cell is **not** an automatic dependency for orange work, unless a selected pathway shows it is. |
| **Test** | Reframed by §2 from placement mechanism to parallel self-assembly. |

### What must not be merged

Three matter-creation tracks stay separate and none of them is this package's
route by default:

| Track | Not success |
|---|---|
| Transforming existing matter | Calling a composition match a completed object |
| Changing nuclear identity | Treating a few nuclei as usable product manufacturing |
| Particle production from energy | Treating electron–positron pairs as evidence of making atoms, water or an orange |

STAR's 2021 result is evidence of **electron–positron pairs** from photon
interactions. ALICE's lead-to-gold work produced **fleeting gold nuclei**.
Neither is a synthesis route. *(Engineering-feasible, both.)*

---

## 4. The first quantitative test

### 4.1 Selected: structural resolution requirement vs pathway capability

**Question.** What is the smallest feature the target specification requires,
and can any Map A route place matter at that scale?

**Why this one.** It tests the weakest transfer assumption in the package,
the parameters are sourced rather than invented, and the answer changes a
decision either way: if the gap is small, Map A is a live route; if it is
orders of magnitude, Map A cannot reach the target as specified and its role
narrows to producing intermediates.

**Method.** State the required feature size from the juice-sac wall
architecture, with a source. State the achievable placement resolution of
each candidate deposition method, with sources. Compare. Report the ratio
with its uncertainty, and state what is assumed rather than measured.

**Acceptance.** The result is the ratio and its uncertainty. A large gap is a
**finding**, not a failure — it redirects Map A rather than closing it.

### 4.2 Deferred, with the reason: the transport model

The candidate

```
∂c/∂t = D_eff ∇²c − r(c)
```

is **not selected as the first test**, and the reason is the discipline this
package is built on: pathway analysis does not yet show that a transport
result would change a decision. §2 points Map C at parallel self-assembly and
Assili et al. points Map B at regulation — **neither points at transport
being the bottleneck**, and declaring it one in advance would be assuming the
answer.

It becomes a justified test when a pathway map shows a transport-limited step
whose resolution changes a choice. At that point: sourced geometry, boundary
and initial conditions, `D_eff` and `r(c)` — or ranges labelled hypothetical
— plus analytical limiting case, unit check, mass balance with boundary
fluxes, positivity where applicable, spatial and temporal refinement,
uncertainty, and comparison against independent observation. Without real
data it is a **sensitivity study**, never biological validation.

A negative result is useful: "a simplified transport model does not explain
the observations, so regulatory or developmental mechanisms are required" is
a real scientific step.

---

## 5. What this package does not claim

- No pathway is selected, endorsed or ranked.
- Nothing here has been physically demonstrated. Vishnu is `NOT_GRANTED` and
  Mahesh is `DIGITAL_ONLY`.
- The water benchmark stays a reference for arithmetic and reproducibility.
  **Water numbers renamed are not orange results.**
- §2's arithmetic constrains a mechanism. It does not price any route, and it
  is not a manufacturing estimate.

## 6. Open, and what would move each

| Open | What would move it |
|---|---|
| Cultivar undecided | An owner decision; the spec is not testable without it |
| Required feature size unsourced | §4.1 — a sourced juice-sac wall dimension |
| Map A resource estimate absent | The §4.1 ratio |
| Juice-sac initiation regulation | Beyond Assili et al.: replication at n>2, and a sweet-orange system |
| Map C parallelism mechanism | The question §2 reframed; no candidate yet |
