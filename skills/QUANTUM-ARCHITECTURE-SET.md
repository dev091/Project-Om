# The quantum-architecture skill set

Five skills. Three take one discipline each from the three leading quantum
architectures. Two encode what **none of the three publishes**, and which
any attempt to combine them needs.

## Where each one comes from

| Skill | Source architecture | The discipline it carries |
|---|---|---|
| `below-threshold-scaling` | Google Willow | Redundancy has a sign, and one measured number sets it. Below threshold, more units is exponentially worse. |
| `zoned-execution` | Quantinuum QCCD | Generate, gate and measure happen in separate zones. A unit that judges its own output is one zone doing two jobs. |
| `modular-coupling` | IBM Heron / Kookaburra | Scale by coupling small units, not by growing one. Evacuate before splitting, then couple deliberately. |
| `error-budget-composition` | **none — the gap between them** | Per-layer numbers multiply. A chain is never better than its worst link, and one unmeasured link makes the budget unmeasured, not optimistic. |
| `fidelity-calibration` | randomized benchmarking | A rate measured on the thing being judged is not a measurement. Zero observed failures is not a zero failure rate. |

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
  — 60 tests, **33/33 mutants killed**. Cross-checks are independent of the
  tools: the n=3 majority against a hand expansion, the Wilson 1/20 interval
  against the standard reference `[0.89%, 23.61%]`, and headroom against a
  recomposition with the stage set to 1.0.
- **Engineering-feasible (published, not reproduced here):** Willow's
  below-threshold surface-code result, QCCD gate fidelities, IBM's modular
  coupling figures, randomized benchmarking.
- **Not claimed:** that this project has built or has access to any quantum
  computer. These are engineering disciplines taken from published results,
  applied to agents and pipelines.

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
