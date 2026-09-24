# Closing the remaining open work — plan

> **Execution:** task-by-task in this session. Each task ends green and
> committed. Steps use `- [ ]`.

**Goal:** close every open item that is mine to close, and state plainly the
four that are not.

**Architecture:** two real gaps remain. The evidence-resolution machinery in
`decomposition.py` exists but no production path reaches it, and 250 of the
repository's 292 guards have never been shown to be enforced by anything.
Both are closed by measurement and wiring, not by new subsystems.

**Spec:** `validation/phase1-status.md` (two unchecked gates) and
`validation/execution-plan-2026-09-23.md` sections 6 and 10.

## Global constraints

- `python3 -m unittest discover tests` with `PYTHONDONTWRITEBYTECODE=1`.
- CI pins CPython **3.12.14**; accumulate floats in a loop, never `sum()`.
- Mutation-test every new rule. A mutant that leaves the suite green has
  proven nothing.
- Never relabel a rejection as a pass. Unknown is never zero.
- No paid services, credentials, physical action, or merging unaccepted work.
- Report times in **EST**.

## What I cannot close, and why

Stated first so the plan is not read as covering them.

| Item | Why it is not mine |
|---|---|
| Freeze v0.1 contracts | An authority decision. Freezing on my own say-so is self-authorization. |
| Vishnu `NOT_GRANTED` | Same. This is why `safety` is permanently UNKNOWN. |
| Mahesh `DIGITAL_ONLY` scope | Same. |
| Calibration set, 73 cases | Needs ground truth established independently of the model, from your domain. Protocol is in `skills/fidelity-calibration`; the cases are not mine to invent. |

Phase 1 therefore **cannot** be completed by this plan. One of its two open
gates closes here; the other is the contract freeze.

## Review focus

Failure modes the tasks must pin, because getting them wrong is silent:

1. A blueprint built with no index must fingerprint **byte-identically** to
   before, or every unevidenced blueprint's provenance moves.
2. Charters supplied with no index must be refused at **construction**, not
   at `plan()` — a kernel that accepts them and resolves nothing is worse
   than one that refuses.
3. A team may not charter a level with a claim it does not own, for the same
   reason `seeds.py` refuses to read ownership out of prose.
4. A resolved node must stay `SPECULATIVE`. Resolving is linkage, not proof.
5. A mutation sweep that finds zero survivors must be reported with its
   Wilson bound, never as a zero rate.

---

## Task 1: `BrahmaEngine` passes its index and charters through

**Files:**
- Modify: `src/brahma/core.py` (constructor, `plan`)
- Test: `tests/test_decomposition_wiring.py` (create)

**Interfaces:**
- Consumes: `build_multiscale_graph(request, index, charters)` from
  `src/brahma/decomposition.py`; `LevelCharter(level, claim_id, team_id)`.
- Produces: `BrahmaEngine(..., level_charters=())`, and
  `BrahmaResearchBlueprint` whose graph carries `status: RESOLVED` nodes.

- [ ] **Step 1: Write the failing tests**

```python
def test_the_production_path_resolves_a_chartered_level(self):
    engine = BrahmaEngine(
        "rev", evidence_index=index(), level_charters=[charter()]
    )
    graph = engine.plan(request()).decomposition_graph
    molecular = next(n for n in graph if n.level == "molecular")
    self.assertEqual(molecular.properties["status"], "RESOLVED")

def test_charters_without_an_index_are_refused_at_construction(self):
    with self.assertRaises(ValueError) as caught:
        BrahmaEngine("rev", level_charters=[charter()])
    self.assertIn("no evidence index", str(caught.exception))

def test_an_unevidenced_blueprint_fingerprints_exactly_as_before(self):
    self.assertEqual(
        BrahmaEngine("rev").plan(request()).provenance_fingerprint,
        "<recorded from main before this change>",
    )

def test_a_resolved_node_is_still_speculative(self):
    engine = BrahmaEngine("rev", evidence_index=index(), level_charters=[charter()])
    for node in engine.plan(request()).decomposition_graph:
        self.assertIs(node.evidence_state, EvidenceState.SPECULATIVE)
```

- [ ] **Step 2: Run them, confirm they fail for the stated reason**

`PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_decomposition_wiring`
Expected: `TypeError: unexpected keyword argument 'level_charters'`.

- [ ] **Step 3: Record the current fingerprint before changing anything**

```bash
python3 -c "
import sys; sys.path.insert(0,'.')
from src.brahma.core import BrahmaEngine
from src.brahma.schemas import BrahmaResearchRequest
r = BrahmaResearchRequest('research','water')
print(BrahmaEngine('rev').plan(r).provenance_fingerprint)"
```

Paste it into the test. A fingerprint test written after the change proves
nothing.

- [ ] **Step 4: Implement**

```python
# src/brahma/core.py, __init__
if level_charters and evidence_index is None:
    raise ValueError(
        "level charters were supplied with no evidence index to resolve "
        "them against; they would silently resolve nothing, which is worse "
        "than being told they cannot be used"
    )
self.level_charters = tuple(level_charters)

# src/brahma/core.py, plan()
graph = build_multiscale_graph(
    request, index=self.evidence_index, charters=self.level_charters
)
```

- [ ] **Step 5: Run the full suite** — 768 + 4 green.

- [ ] **Step 6: Commit**

---

## Task 2: charters derived from the Council, ownership-checked

**Files:**
- Modify: `src/council/seeds.py` (add `level_charters_for`)
- Test: `tests/test_decomposition_wiring.py`

**Interfaces:**
- Consumes: `CouncilSeedRegistry`, `SeedCharter.claim_ids`.
- Produces: `level_charters_for(registry, levels: Mapping[str, str])
  -> tuple[LevelCharter, ...]`, where `levels` maps a level name to a claim
  id. Raises when no declared team owns that claim.

- [ ] **Step 1: Write the failing tests**

```python
def test_a_charter_is_derived_from_the_owning_team(self):
    charters = level_charters_for(registry(), {"molecular": "CLM:WAT:MOLECULAR:v1"})
    self.assertEqual(charters[0].team_id, "chemistry_molecular")

def test_a_claim_no_team_owns_cannot_charter_a_level(self):
    with self.assertRaises(ValueError) as caught:
        level_charters_for(registry(), {"molecular": "CLM:WAT:ORPHAN:v1"})
    self.assertIn("no declared team owns", str(caught.exception))

def test_the_level_to_claim_mapping_is_declared_not_inferred(self):
    """A claim mentioning 'molecular' does not thereby describe that level."""
    self.assertEqual(level_charters_for(registry(), {}), ())
```

- [ ] **Step 2: Run, confirm ImportError.**

- [ ] **Step 3: Implement** in `src/council/seeds.py`:

```python
def level_charters_for(registry, levels):
    """Charters for declared level->claim pairs, attributed to their owner.

    The mapping is an input. Ownership is looked up, never guessed: a claim
    whose statement mentions a level does not thereby describe it.
    """
    from src.brahma.decomposition import LevelCharter

    charters = []
    for level, claim_id in levels.items():
        owner = registry.owner_of(claim_id)
        if owner is None:
            raise ValueError(
                f"no declared team owns {claim_id!r}, so no team can charter "
                f"{level!r} with it"
            )
        charters.append(
            LevelCharter(level=level, claim_id=claim_id, team_id=owner)
        )
    return tuple(charters)
```

Add `CouncilSeedRegistry.owner_of(claim_id)` if absent.

- [ ] **Step 4: Run the suite.**
- [ ] **Step 5: Mutation-test the new guards** with
      `scripts/mutate_guards.py`; every survivor gets a test.
- [ ] **Step 6: Commit, and tick the Phase 1 gate** in
      `validation/phase1-status.md` line 18.

---

## Task 3: measure the 250 unmeasured guards

**Files:**
- Modify: `scripts/mutate_guards.py` (accept several modules)
- Create: `validation/mutation-table-2026-09-23.md`

- [ ] **Step 1: Sweep each module**

```bash
for m in src/council/operations.py src/council/evidence.py \
         src/brahma/schemas.py src/council/panel.py \
         src/brahma/generation.py src/vishnu/core.py \
         src/trimurti/improvement.py src/council/routing_contract.py \
         src/mahesh/core.py src/runtime/proposer.py \
         src/brahma/feasibility.py; do
  python3 scripts/mutate_guards.py "$m" /tmp/mut && \
  python3 scripts/mutate_guards.py --run /tmp/mut "$m"
done
```

- [ ] **Step 2: Record every survivor** with its line and guard text. This
      is the finding; do not fix anything yet.

- [ ] **Step 3: Bound the result** — for each module,
      `python3 skills/fidelity-calibration/calibrate.py --observed <k>/<n>`.
      A clean sweep is reported with its Wilson upper bound, never as zero.

- [ ] **Step 4: Commit the table before writing any test**, so the
      before-state is on record and cannot be quietly improved.

---

## Task 4: pin every survivor

**Files:**
- Create: `tests/test_<module>_guards.py` per module with survivors

- [ ] **Step 1** For each survivor, write a test that pins a **distinctive
      message**, never bare `ValueError`. Several guards crash a line or two
      later with the same exception type for an unrelated reason.
- [ ] **Step 2** Choose the **discriminating input**: the one that
      constructs cleanly with the guard removed. Where a second guard would
      also fire, the test proves nothing.
- [ ] **Step 3** Re-sweep. Expect all killed.
- [ ] **Step 4** Update the table with the after-state and its bound.
- [ ] **Step 5** Commit.

---

## Task 5: merge PR #256

- [ ] **Step 1** Full suite green on the branch.
- [ ] **Step 2** Confirm the merge is clean against `origin/main`.
- [ ] **Step 3** Merge. This is the one action that activates
      `.github/workflows/om-daily-cycle.yml`, refreshes the stale CI gate,
      and puts every test on `main`.
- [ ] **Step 4** Report what merging did and did not close.

---

## Done means

- Both tasks 1–2 green, Phase 1 gate at line 18 ticked.
- Every guard in `src/` measured, survivors pinned, table committed with
  bounds rather than bare counts.
- #256 merged.
- The four blocked items restated, unchanged, as yours.
