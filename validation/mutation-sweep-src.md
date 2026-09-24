# Mutation sweep — every guard in `src/`

Every `if` in `src/` whose body raises had its condition replaced with
`False`, one at a time, and the full suite run against each. A guard that
survives is a rule the suite does not enforce: it could be deleted and CI
would stay green.

**This file records the before-state deliberately, committed before any test
was written for it.** A measurement improved before it is published is not a
measurement.

## Result

| | guards | killed | **survived** |
|---|---|---|---|
| whole of `src/` | **297** | 220 | **77** |

`77` rules across the repository were enforced by nothing.

## What the number licenses

```
$ python3 skills/fidelity-calibration/calibrate.py --observed 77/297
observed  : 77/297 = 25.93% [21.27%, 31.19%] at 95%
```

The interval matters more than the point estimate here: the survival rate is
not "about a quarter", it is somewhere in that band, and a later sweep that
moves inside the band has not necessarily improved anything.

This covers **one mutation operator**. Guard removal says nothing about
off-by-one boundaries, flipped comparisons or wrong constants, so a clean
module is one whose refusals are pinned, not one that is correct.

## Per module, worst first

| module | guards | killed | survived |
|---|---|---|---|
| `src/brahma/generation.py` | 15 | 6 | 9 |
| `src/council/operations.py` | 28 | 20 | 8 |
| `src/vishnu/core.py` | 14 | 6 | 8 |
| `src/brahma/feasibility.py` | 11 | 4 | 7 |
| `src/trimurti/improvement.py` | 13 | 6 | 7 |
| `src/council/panel.py` | 15 | 11 | 4 |
| `src/mahesh/core.py` | 12 | 8 | 4 |
| `src/vishnu/memory.py` | 7 | 3 | 4 |
| `src/brahma/decomposition.py` | 7 | 4 | 3 |
| `src/om_dsl/substrate.py` | 7 | 4 | 3 |
| `src/runtime/proposer.py` | 11 | 8 | 3 |
| `src/simulation/water_reference.py` | 9 | 6 | 3 |
| `src/council/quality.py` | 2 | 0 | 2 **100%** |
| `src/council/routing_contract.py` | 13 | 11 | 2 |
| `src/om_dsl/biosynthesis.py` | 7 | 5 | 2 |
| `src/trimurti/autonomy.py` | 8 | 6 | 2 |
| `src/brahma/schemas.py` | 21 | 20 | 1 |
| `src/council/calibration.py` | 1 | 0 | 1 **100%** |
| `src/council/evidence.py` | 25 | 24 | 1 |
| `src/council/identifiers.py` | 8 | 7 | 1 |
| `src/council/physics_verifier.py` | 1 | 0 | 1 **100%** |
| `src/runtime/smoke.py` | 2 | 1 | 1 |
| `src/brahma/evidence_adapter.py` | 1 | 1 | 0 |
| `src/runtime/providers.py` | 3 | 3 | 0 |
| `src/trimurti/cycle.py` | 2 | 2 | 0 |
| `src/brahma/resources.py` | 42 | 42 | 0 |
| `src/brahma/core.py` | 3 | 3 | 0 |
| `src/council/seeds.py` | 9 | 9 | 0 |

Three modules -- `council/quality.py`, `council/physics_verifier.py` and
`council/calibration.py` -- have **every** guard unenforced. They are small,
which is how it happened and is not an excuse: a module whose every refusal
can be deleted silently is a module whose refusals are decoration.

## Every survivor

### `src/brahma/generation.py` — 9 of 15

- line 62: `if not isinstance(self.cycle_id, str) or not self.cycle_id.strip():`
- line 65: `if isinstance(self.max_pathways, bool) or not isinstance( self.max_pat`
- line 100: `if not isinstance(self.assumption, ResearchAssumption):`
- line 140: `if isinstance(suppressed_shapes, (str, bytes, bytearray)):`
- line 151: `if isinstance(seeds, (str, bytes, bytearray)):`
- line 245: `if not shape:`
- line 97: `if not isinstance(value, str) or not value.strip():`
- line 158: `if not isinstance(candidate, PathwaySeed):`
- line 178: `if not isinstance(seed, PathwaySeed):`

### `src/council/operations.py` — 8 of 28

- line 34: `if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", value):`
- line 63: `if not isinstance(teams, list) or not teams:`
- line 139: `if len(task_ids) != len(set(task_ids)):`
- line 142: `if len(agents) != len(manifest["roster"]):`
- line 208: `if status not in ("completed", "failed"):`
- line 254: `if set(counts) - set(STATES):`
- line 228: `if output is not None and not isinstance(output, str):`
- line 147: `if agent is None or any(task[key] != agent[key] for key in ("team_id",`

### `src/vishnu/core.py` — 8 of 14

- line 99: `if limit < 0:`
- line 104: `if self.key != other.key or self.unit != other.unit:`
- line 124: `if not isinstance(self.outcome, MeasurementOutcome):`
- line 126: `if self.outcome is not MeasurementOutcome.UNMEASURED:`
- line 151: `if self.passed and any( d.outcome is MeasurementOutcome.EXCEEDED for d`
- line 333: `if not evidence:`
- line 87: `if not isinstance(value, str) or not value.strip():`
- line 127: `if self.tolerance is None or self.magnitude is None:`

### `src/brahma/feasibility.py` — 7 of 11

- line 270: `if not pathways:`
- line 647: `if ledger is not None and not isinstance(ledger, ResourceLedger):`
- line 122: `if not isinstance(self.dimension, FeasibilityDimension):`
- line 124: `if not isinstance(self.verdict, DimensionVerdict):`
- line 162: `if not isinstance(self.pathway_id, str) or not self.pathway_id.strip()`
- line 178: `if duplicates:`
- line 167: `if not isinstance(item, DimensionAssessment):`

### `src/trimurti/improvement.py` — 7 of 13

- line 109: `if isinstance(self.evidence, (str, bytes, bytearray)):`
- line 132: `if not isinstance(engine, str) or not engine.strip():`
- line 153: `if not isinstance(observation, Observation):`
- line 170: `if not isinstance(delta, RuleDelta):`
- line 84: `if not isinstance(value, str) or not value.strip():`
- line 101: `if not isinstance(value, str) or not value.strip():`
- line 118: `if not isinstance(item, Observation):`

### `src/council/panel.py` — 4 of 15

- line 68: `if not isinstance(failures, int) or not isinstance(trials, int):`
- line 198: `if isinstance(checkers, bool) or not isinstance(checkers, int) or chec`
- line 173: `if not isinstance(self.sufficiency, Sufficiency):`
- line 196: `if not 0.0 <= float(value) <= 1.0:`

### `src/mahesh/core.py` — 4 of 12

- line 140: `if not str(self.plan_id).strip():`
- line 203: `if isinstance(learned_growth_modes, (str, bytes, bytearray)):`
- line 224: `if not str(mode).strip():`
- line 245: `if not normalised:`

### `src/vishnu/memory.py` — 4 of 7

- line 101: `if self.limit <= 0:`
- line 103: `if self.magnitude < 0:`
- line 143: `if isinstance(window, bool) or not isinstance(window, int):`
- line 89: `if not isinstance(value, str) or not value.strip():`

### `src/brahma/decomposition.py` — 3 of 7

- line 93: `if isinstance(charters, (str, bytes, bytearray)):`
- line 74: `if not isinstance(self.team_id, str) or not self.team_id.strip():`
- line 104: `if not isinstance(charter, LevelCharter):`

### `src/om_dsl/substrate.py` — 3 of 7

- line 113: `if not isinstance(self.element, Mahabhuta):`
- line 123: `if not isinstance(value, str) or not value.strip():`
- line 186: `if not isinstance(value, str) or not value.strip():`

### `src/runtime/proposer.py` — 3 of 11

- line 114: `if not isinstance(self.verdict, ProposalVerdict):`
- line 185: `if not isinstance(proposal, EvidenceProposal):`
- line 239: `if isinstance(proposals, (str, bytes, bytearray)):`

### `src/simulation/water_reference.py` — 3 of 9

- line 97: `if not isinstance(manifest, dict):`
- line 128: `if value < 0:`
- line 162: `if not all(checks.values()):`

### `src/council/quality.py` — 2 of 2

- line 33: `if missing:`
- line 38: `if value < 0 or value > 5:`

### `src/council/routing_contract.py` — 2 of 13

- line 167: `if not isinstance(self.state, ExecutionState):`
- line 238: `if not isinstance(value, int) or isinstance(value, bool) or value < 0:`

### `src/om_dsl/biosynthesis.py` — 2 of 7

- line 124: `if not isinstance(self.finding, str) or not self.finding.strip():`
- line 127: `if isinstance(self.source_ids, (str, bytes, bytearray)):`

### `src/trimurti/autonomy.py` — 2 of 8

- line 409: `if __name__ == "__main__":`
- line 135: `if not isinstance(self.question, str) or not self.question.strip():`

### `src/brahma/schemas.py` — 1 of 21

- line 49: `if not isinstance(value, str):`

### `src/council/calibration.py` — 1 of 1

- line 24: `if not points:`

### `src/council/evidence.py` — 1 of 25

- line 166: `if not isinstance(value, str):`

### `src/council/identifiers.py` — 1 of 8

- line 94: `if prefix not in COUNCIL_ID_PREFIXES:`

### `src/council/physics_verifier.py` — 1 of 1

- line 25: `if not check.passed:`

### `src/runtime/smoke.py` — 1 of 2

- line 220: `if __name__ == "__main__":`

## Reproduce

```bash
python3 scripts/mutate_guards.py <module> /tmp/mut
python3 scripts/mutate_guards.py --run /tmp/mut <module>
```
