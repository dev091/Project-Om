# Quantum capability on a CPU — what is real, what is not yet

`src/quantum/` runs on the standard library alone: no GPU, no NumPy, no
network. Everything below was measured on a 4-core container.

## Three capabilities, each with its ceiling

| Capability | Module | What it does on a CPU | Ceiling | Grade |
|---|---|---|---|---|
| Exact qubit simulation | `statevector.py` | Every amplitude, exact to floating point. 18 qubits, 35 gates: ~2 s | 2**n memory: 20 qubits = 16 MiB, 30 = 16 GiB. Refuses above 22 unless raised deliberately | Demonstrated |
| Low-entanglement simulation | `mps.py` | 100-qubit GHZ state, prepared and sampled, in ~0.05 s and under 1000 stored amplitudes | Bond dimension tracks entanglement; deep random circuits blow it up. Truncation is counted: `distance_bound` is a proven upper bound on the error, and tests check it against the exact answer | Demonstrated |
| Quantum-inspired optimisation | `anneal.py` | Simulated quantum annealing (path-integral Monte Carlo) on Ising problems, next to classical SA and an uncoupled-replica control | Classical algorithm. Can win on some landscapes, lose on others. No separable advantage here so far | Frontier (literature split by instance class) |

## The question that is not answered by assertion

"Does quantum-inspired beat classical?" is answered by
`src/quantum/improve.py`, a second track of the self-improvement loop, which
runs daily. Planted instances have a known ground energy. Every candidate
gets the same budget of spin updates. The pick is made on dev and scored
once on a sealed holdout. Every cycle, the best quantum-inspired entry and
the best classical entry (both fixed on dev) are scored on that holdout, so
the question gets an answer whichever family wins.

The classical side includes the control that matters: **the same replicas
as SQA, uncoupled.** SA and SQA both use heat-bath acceptance. The only
difference between SQA and its control is the transverse-field coupling.

**QANNEAL-0001 (8×8 grid, 48 loops, 6400 updates per run, 320 holdout runs):**

| on the holdout | ground state found |
|---|---|
| default SA (baseline) | 121/320 = 37.8% [32.7%, 43.2%] |
| chosen on dev: uncoupled replicas `P=5, beta 3` | 173/320 = 54.1% [48.6%, 59.4%] |
| best quantum-inspired on dev: SQA `P=4, beta 3, G 3→0.01` | 189/320 = 59.1% [53.6%, 64.3%] |

Decision: **RETAIN** the replicas over the default SA. On the holdout,
quantum-inspired vs classical: **no separable difference** (the intervals
overlap). SQA's point rate is higher, but a higher point inside overlapping
intervals is not a result.

## Two defects found by testing, not by the benchmark

1. **Non-ergodic updates.** The first SQA used Metropolis acceptance.
   Metropolis accepts every zero-cost move for certain, and with sites
   visited in a fixed order a domain wall gets pushed to the end of the
   sweep and annihilated. An 8-slice free spin gave a replica correlation of
   0.98 against an exact 0.930. Both annealers now use heat-bath acceptance,
   and a test holds the correlation to the exact formula at two field
   strengths.
2. **The coupling was not what helped.** Mutation testing flipped the sign
   of the replica coupling and the suite stayed green. After the heat-bath
   fix, on 80 non-holdout runs, coupled, anti-coupled and uncoupled replicas
   found the ground state 53, 53 and 54 times. The early "SQA beats SA" came from running several
   replicas, not from the quantum-inspired part. That is why the uncoupled
   control is now in the grid.

An unrecorded trial of cycle 1 ran with the Metropolis defect and without
the control. Its holdout numbers were seen before both fixes. Neither fix
was chosen by looking at them. One came from a physics check, the other from
a mutation on non-holdout instances. The acceptance rule did not change.

## What would move "quantum power on a CPU" further

A general quantum speedup reproduced on a classical machine is **not known**
for generic circuits. The best current belief is that it cannot be done in
general, but that belief rests on complexity conjectures, not a proof. It is
graded **Speculative**: nobody has shown it, which is not the same as
impossible. What has happened, repeatedly, is narrower and real:

- **Dequantisation.** Some proposed quantum speedups have classical
  algorithms that nearly match them (Tang, 2018, recommendation systems).
  Each result covers one problem class. *Moves it:* a dequantisation result
  for a problem Om actually needs.
- **Tensor-network catch-up.** Circuits once put forward as beyond classical
  reach were later simulated with tensor networks on classical hardware.
  *Moves it:* entanglement structure in Om's target problems that keeps bond
  dimension small, measured with `mps.py`'s bond dimensions.
- **Quantum-inspired heuristics.** SQA and its relatives sometimes win.
  *Moves it:* a `QANNEAL` cycle whose verdict is "quantum-inspired ahead"
  against the uncoupled-replica control, on an instance class that matters
  to Om.

## Where this meets the orange

Atom-level assembly is quantum chemistry at the bottom. The first molecule
is done end to end on the CPU simulator, `src/quantum/chem.py`, with no
library beyond the standard one:

    H2 geometry -> STO-3G integrals -> Hartree-Fock -> MO integrals
      -> Jordan-Wigner, 4 qubits, 14 Pauli terms
      -> exact diagonalisation, and VQE on the state-vector simulator

Every stage is pinned to Szabo & Ostlund's tabulated calculation (STO-3G,
zeta 1.24, R = 1.4 bohr):

| quantity | published | reproduced here |
|---|---|---|
| overlap S12 | 0.6593 | 0.6593 |
| (11\|11), (22\|11), (21\|11), (21\|21) | 0.7746, 0.5697, 0.4441, 0.2970 | same to 4 decimals |
| MO h11, h22 | −1.2528, −0.4756 | same |
| MO (11\|11), (22\|22), (11\|22), (12\|12) | 0.6746, 0.6975, 0.6636, 0.1813 | same |
| orbital energies | −0.5782, 0.6703 | same |
| Hartree-Fock energy | −1.1167 Ha | −1.116714 Ha |
| full CI energy | −1.1373 Ha | −1.137276 Ha |
| VQE (one-parameter UCC doubles) | — | −1.137276 Ha, 1e-14 Ha from exact |

Grade: **Demonstrated, reproduced in OM** for the textbook numbers. The
whole run takes 0.4 s. VQE lands on the exact answer because for two
electrons in two orbitals the single double-excitation ansatz *is* full CI;
that is a property of H2, not of VQE.

**What this does not reach.** Only s-type Gaussian integrals exist here, so
the same code stops at H2 and helium-like systems. The number that moves it
is p-type integrals (Obara-Saika recursion), which open LiH (12 qubits) and
H2O (14 qubits) inside the 22-qubit state-vector ceiling, each with a
published energy to land on first. Beyond that the exact method is out of
reach and the MPS, with its bond dimension as the measured cost, is the
honest tool.
