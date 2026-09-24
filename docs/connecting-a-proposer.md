# Connecting a model to Project-Om

**Status today: neither model is connected, and connecting one would not by
itself let it contribute anything.**

There are two separate conditions and both are open. Provisioning is the easy
one. Measurement is the one that decides.

```
  declared  ──▶  provisioned  ──▶  measured  ──▶  admits proposals
   (done)        (your step)      (not started)      (blocked)
```

Check the current state at any time:

```bash
python3 -c "
import sys; sys.path.insert(0,'.')
from src.runtime.proposer import proposer_readiness
for n in ('hermes-agent','jev-structured-decision'):
    r = proposer_readiness(n)
    print(n, r['locality'], 'provisioned' if r['provisioned'] else r['detail'])
"
```

---

## Hermes — allowed, and the one to do first

Hermes is `LOCAL`. It needs a binary, **not a credential**, so it sits inside
this project's local-first constraint rather than against it. Nothing about
connecting it involves a paid service or a billing change.

It cannot run in the session container: no `ollama`, no GPU, 15 GB of RAM.
It runs on **your** machine.

```bash
# 1. the runtime
curl -fsSL https://ollama.com/install.sh | sh

# 2. the model. Tags move -- check ollama.com/library/hermes3 for the
#    current names and pick by what your VRAM holds.
ollama pull hermes3:8b

# 3. confirm the endpoint the registry expects
curl http://localhost:11434/v1/models
```

`resolve("hermes-agent")` stops refusing once `ollama` is on `PATH`.

**Hardware, roughly.** A 14B model at Q4_K_M needs about 8.5 GB, so a 12 GB
card runs it with headroom. An RTX 3060 12GB at about **$329** is the cheapest
card that does, at ~$27 per GB of VRAM — better value than a shortage-inflated
4060 Ti 16GB. *(Engineering-feasible: quantised model sizes are published;
prices were checked live and move.)*

---

## Jev — blocked, and the block is yours to lift, not mine

Jev is `EXTERNAL`. It needs `OM_JEV_API_KEY` and `OM_JEV_BASE_URL`, and it is
a **paid early-access API**.

That collides directly with this project's standing constraint, which you
wrote:

> *Local-first. No silent fallback to an external provider. No paid services,
> credentials, or billing changes.* — `CLAUDE.md`, constraint 5

So the registry records it as **blocked by policy, not by absence**:

> *Provisioning it is an operator decision made outside this repository, and a
> record produced through it would have to say so.*

If you decide to lift that, the steps are yours:

```bash
export OM_JEV_BASE_URL="..."   # from your Jev account
export OM_JEV_API_KEY="..."    # never committed, never in the repo
```

Three things to know before you do:

1. **It is external.** Anything sent to it leaves this machine. Decide what
   may go and what may not, before the first call.
2. **The registry caps its role.** *"Candidate for routing and stopping
   decisions only, never for research reasoning or code generation."* That
   cap is in the code, not a suggestion.
3. **Its live behaviour is UNVERIFIED here.** Offline adapter tests exist;
   nothing has observed the real API.

---

## Both: provisioning is necessary, not sufficient

`ProposalGate` refuses every proposal from a proposer whose **false-proposal
rate has never been measured** — the rate at which it offers a claim its
sources do not support. This is not caution for its own sake: below a
single-unit accuracy of 0.5, more proposals make the index *worse*, so the
sign of the effect is unknown, not merely its size.

What a measurement costs, from `skills/fidelity-calibration`:

| to claim | you need |
|---|---|
| false-proposal rate below 5% on a clean run | **73** consecutive clean cases |
| the rate pinned near 5% to ±2pp | **457** labelled cases |

And the protocol matters as much as the count:

- Ground truth established **independently of the model** being measured.
- The set **held out**, and **sized before the run** — stopping at the
  favourable *n* is a choice, not a measurement.
- Scored **per model**, never averaged across both. An average hides the one
  that is below threshold.

The gate reads the **upper bound** of that interval, never the point
estimate. A proposer measured 1/20 has a 5% point estimate and a **23.61%**
upper bound, and is refused against a 5% ceiling. A claim that survives only
the flattering end of its own uncertainty is not a claim.

---

## What a connected model may and may not do

| May | May not |
|---|---|
| Propose a claim id, a statement, and the source ids it cites | Carry an evidence grade — `EvidenceProposal` has no such field |
| Cite sources already in the index | Mint a source. An invented citation is the failure a reader is least able to catch |
| Have its refusals recorded with reasons | Write to the index. The gate rules; applying is a separate step |
| Be measured, and then admitted | Enter the autonomous daily cycle, ever |

That last row is load-bearing. The daily cycle's whole claim is that it runs
with **no model in the path**, and a test asserts that `src/trimurti/autonomy.py`
and `src/trimurti/cycle.py` mention no provider and no proposer. Connecting a
model does not change what the cycle does.

---

## Order of work

1. **Hermes on your machine** — allowed, free, no credential, no policy change.
2. **Build a calibration set** — 73 cases with independently known answers,
   sized before the run. This is the actual bottleneck and it is manual.
3. **Measure**, then pass the result to `ProposalGate` as a `MeasuredRate`.
4. **Jev** — only if you decide the paid/external trade is worth it, and only
   with the provenance of anything it touches recorded as externally derived.
