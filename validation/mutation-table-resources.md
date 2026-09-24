# Mutation table — `src/brahma/resources.py`

Closes R5 F7 ("no committed mutation table") and corrects R5 F5
("thirteen unpinned rules"): the measured number is **21**, not thirteen.
The old figure was counted by hand, and undercounting by eight is the
argument for measuring rather than reading.

## Method

Every `if` in the module whose body raises is a guard. Each one's condition
was replaced with `False` in turn — the rule stops being enforced — and the
full suite was run against the result.

This is a real semantic change and not the no-op that has fooled five prior
agents here: deleting the `if` while leaving its body still raises
unconditionally, which is a different program, not an unguarded one.

Reproduce:

```bash
python3 scripts/mutate_guards.py src/brahma/resources.py /tmp/mut
python3 scripts/mutate_guards.py --run /tmp/mut src/brahma/resources.py
```

## Result

| | guards | killed | survived |
|---|---|---|---|
| before `tests/test_resource_guards.py` | 42 | 21 | **21** |
| after | 42 | **42** | 0 |

Half the module's guards refused things that no test required it to refuse.
Any of those twenty-one rules could have been deleted and the suite would
have stayed green.

## What the clean sweep licenses, and what it does not

**42/42 is not a zero survival rate.** Per
`skills/fidelity-calibration`:

```
$ python3 skills/fidelity-calibration/calibrate.py --observed 0/42
observed  : 0/42 = 0.00% [0.00%, 8.38%] at 95%
  zero failures is NOT a zero rate. The 95% upper bound
  is 8.38% (rule of three: 7.14%).
```

So the supportable claim is **"guard survival below 10%"**, not "below 5%" —
that would need 73 clean mutants and there are only 42 guards in the module.
The ceiling here is set by how many guards exist, which is worth saying
plainly: a small module cannot earn a tight bound by being well tested.

**It covers one mutation operator.** Guard removal says nothing about
off-by-one boundaries, flipped comparisons, or wrong constants. A 42/42 sweep
is evidence that the module's refusals are pinned, not that the module is
correct.

## The twenty-one that were unpinned

| line | guard |
|---|---|
| 74 | `prefix not in RESOURCE_ID_PREFIXES` |
| 76 | identifier must be a string |
| 79 | identifier length ceiling |
| 94 | `_nonblank` |
| 100 | `_text_tuple` bare string |
| 107 | `_text_tuple` duplicates |
| 113 | `_source_ids` bare string |
| 122 | `_source_ids` duplicates |
| 128 | digest shape |
| 130 | all-zero placeholder digest |
| 261 | `physical_device_present` must be a boolean |
| 332 | quantity `note` must be a string |
| 343 | UNKNOWN must be labelled SPECULATION |
| 351 | KNOWN value must be a Decimal |
| 353 | KNOWN value must be finite |
| 373 | UNVERIFIED_SOURCE_VALUE requires a source id |
| 514 | ledger boundary must be typed |
| 526 | ledger quantities must be typed |
| 541 | ledger `note` must be a string |
| 578 | an unaccounted kind is not zero |
| 762 | an estimate must be a number or None |

Line 578 is worth singling out: *"an unaccounted kind is not zero"* is the
rule this module exists for, quoted in its own docstring and in `CLAUDE.md`
as constraint 7, and nothing tested it.

## Two tests that would have passed for the wrong reason

Both are recorded because the mistake is invisible once made:

- `physical_device_present` is tested with **0**, not 1. With 1, removing the
  type guard still raises — the simulation-only rule catches the truthy value
  — so the test would pass while the rule stayed unpinned.
- `KNOWN value must be finite` is tested with `Decimal("Infinity")`. Without
  the guard it constructs cleanly, because `Infinity < 0` is False and the
  negativity rule lets it through.

Every assertion in `tests/test_resource_guards.py` pins a distinctive
message rather than `ValueError` alone, because several of these guards crash
a line or two later with the same exception type for an unrelated reason.
