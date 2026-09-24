# The quantum-architecture skill set

Five skills. Three take one discipline each from the three leading quantum
architectures. Two encode what **none of the three publishes**, and which
any attempt to combine them needs.

## Where each one comes from

| Skill | Source architecture | The discipline it carries |
|---|---|---|
| `below-threshold-scaling` | Google Willow | Redundancy has a sign, and one measured number sets it. Below threshold, more units is exponentially worse. |
| `zoned-execution` | Quantinuum QCCD | Generate, gate and measure happen in separate zones. Correlation between checkers sets an escape-rate **floor** no panel size can cross. |
| `modular-coupling` | IBM Heron / Kookaburra | Scale by coupling small units, not by growing one. Dilution vs handoff cost has an interior optimum — and at zero dilution, **do not split at all**. |
| `error-budget-composition` | **none — the gap between them** | Per-layer numbers multiply. A chain is never better than its worst link, and one unmeasured link makes the budget unmeasured, not optimistic. |
| `fidelity-calibration` | randomized benchmarking | A rate measured on the thing being judged is not a measurement. Zero observed failures is not a zero failure rate. |

## Every skill computes

All five ship a tool. A skill that makes a quantitative claim and cannot
produce the number is an opinion with a citation.

| Skill | Tool | Answers |
|---|---|---|
| `below-threshold-scaling` | `threshold.py` | Required N, effective N under correlation, sample size |
| `zoned-execution` | `zones.py` | Escape rate, the floor correlation imposes, useful panel size |
| `modular-coupling` | `coupling.py` | Whether to split, into how many, measured dilution exponent |
| `error-budget-composition` | `budget.py` | End-to-end error, worst link, headroom per stage |
| `fidelity-calibration` | `calibrate.py` | Wilson interval, clean runs needed, sample size |

Each tool exits non-zero on the negative verdict, so any of them drops
straight into a gate.

## Calling the tools

```bash
python3 skills/<skill>/<tool>.py ...          # from the repository root
python3 <base directory>/<tool>.py ...        # from anywhere; the harness
                                              # prints the base directory
```

Every documented invocation is executed by
`tests/test_quantum_skill_tools.py` from the repository root, so a command
that stops working fails the suite rather than failing a reader.

**Both the text and the tools are read at invocation.** Editing an installed
`SKILL.md` takes effect on the next invocation, in the same session. Verified
by invoking a skill after a path fix and reading the new path back.

An earlier note here claimed the text was cached at session start. It was
wrong, and the mistake is worth keeping because it is an easy one: a skill
invoked shortly before a fix showed the old text, and the obvious reading was
caching. The real explanation was ordering -- the file still held the old text
at that moment. Two observations, one of them misattributed, is not a
mechanism. Check the file's content at the time of the call before concluding
anything about caching.

## Two results that invert the obvious advice

**More reviewers is sometimes worthless, not merely inefficient.** Four
vetoers at `q=0.45` escape 4.10% when independent and **24.55%** when they
share the generating context — 6.0x worse. Worse, the floor at `rho=0.5` is
22.50%, so a 5% target is unreachable at *any* panel size. Add reviewers or
separate them: only one of those works, and which one is arithmetic.

**Decomposition is sometimes strictly wrong.** With dilution exponent
`gamma = 0`, splitting a 60-responsibility unit loses at every `k` and at
every handoff rate — the monolith wins outright. Only at `gamma > 0` does an
interior optimum exist (at `gamma=0.5, h=0.995`: split into 13, error
37.28% → 17.24%). "Decompose" is not a default; it is a claim about `gamma`,
and `gamma` is measurable from two observed unit sizes.

## Why the last two are the part that matters

Each of the three machines publishes a **per-layer** figure and stops there.
Willow reports logical error per cycle. QCCD reports two-qubit gate fidelity.
Modular coupling reports coupler fidelity. All three are real. None of them
answers "will the program work", and combining the three papers does not
produce that answer either — because the three guarantees are local and the
composition rule is not in any of them.

That leaves two holes, and they are load-bearing:

1. **Composition.** `below-threshold-scaling` tells you what N you need
   *given p*. It does not tell you what happens when your N-unit stage sits
   in a chain of eight other stages. 99.9% per gate across 100 gates is
   **90.5%** end to end. Optimising a non-dominant stage buys near zero.
   `error-budget-composition` computes this exactly and refuses to emit a
   number when any link is unmeasured.

2. **Where p comes from.** `below-threshold-scaling` and
   `error-budget-composition` are both unusable without a per-unit number,
   and almost every number that exists in practice was obtained circularly —
   by scoring a unit on the cases it is already judging, or against its own
   output. Quantum hardware solved this by refusing to read fidelity off the
   computation and running a separate protocol with a constructed ground
   truth instead. `fidelity-calibration` is that protocol, plus the
   arithmetic showing that ten clean runs is compatible with a **27.75%**
   true failure rate.

So the honest form of "better than the three combined" is this: the three
skills give you what each machine does. The two new ones give you what is
required to put them in the same system and still be able to say what the
system's error rate is. Without them, three correct local disciplines compose
into an unquantified whole.

## What is demonstrated and what is cited

- **Demonstrated (reproduced here):** every number printed by `threshold.py`,
  `budget.py` and `calibrate.py`. Pinned by `tests/test_quantum_skill_tools.py`
  — 93 tests, **59/59 mutants killed**. Cross-checks are independent of the
  tools: the n=3 majority against a hand expansion, the Wilson 1/20 interval
  against the standard reference `[0.89%, 23.61%]`, and headroom against a
  recomposition with the stage set to 1.0.
- **Engineering-feasible (published, not reproduced here):** Willow's
  below-threshold surface-code result, QCCD gate fidelities, IBM's modular
  coupling figures, randomized benchmarking.
- **Not claimed:** that this project has built or has access to any quantum
  computer. These are engineering disciplines taken from published results,
  applied to agents and pipelines.

## Two survivors that were real unpinned rules

Mutation testing caught two rules the tests had not pinned, and both were
design faults rather than missing assertions:

- `required_k` returned `None` for "the floor forbids this" **and** for "I
  hit my iteration cap". Deleting the floor check left the search running to
  the cap, which returned `None` too — the same answer for a different
  reason, invisible to any test. The cap now raises.
- The search started at `k=1` but nothing tested a case whose answer *was*
  1, so starting at 2 survived. A panel sizer that cannot answer "one is
  enough" over-orders every time.

## Two bugs these tests found in their own tools

Worth recording, because both would have shipped as confident wrong numbers:

- `wilson()` returned a lower bound of `6.9e-18` at zero observed failures —
  an interval that did not contain its own point estimate. The degenerate
  ends are now exact rather than clamped.
- `headroom()` computed "value of perfecting this stage" as
  `product / stage.p`, with a special case for `p == 0.0` that set the rest
  of the chain to perfect. A dead stage was therefore reported as worth the
  entire budget regardless of what else was failing. It now recomputes the
  product of the other stages.

## The open gap this set names

`fidelity-calibration` exists because **per-reviewer fidelity in this project
has never been measured.** Until it is, no ensemble, quorum or veto design
here has a known sign — `below-threshold-scaling`'s own iron rule, applied to
the Council. The skill does not close that gap. It states the protocol that
would, and the sample sizes it costs.
