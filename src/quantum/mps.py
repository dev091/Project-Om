"""Matrix-product-state simulation: many qubits on a CPU, when entanglement is low.

A state-vector stores 2**n amplitudes. An MPS stores one small tensor per
qubit, joined by bonds of dimension at most `chi`, so memory grows as
n * chi**2 instead of 2**n. A 100-qubit GHZ state needs bond dimension 2 and
fits in kilobytes.

**What it cannot do.** Bond dimension tracks entanglement. A circuit that
entangles deeply -- random circuits at depth, most of what quantum advantage
is claimed for -- drives the bond dimension up exponentially, and then the
MPS is no cheaper than the state-vector. `chi` caps it; beyond the cap the
state is truncated, and the truncation is **counted, never hidden**:

- every truncation records its discarded weight eps (squared norm dropped);
- `distance_bound` is the sum over truncations of sqrt(2 - 2 sqrt(1 - eps)),
  the exact distance each renormalised truncation moves a normalised state.
  Gates are unitary and preserve distance, so by the triangle inequality the
  final MPS is within that 2-norm distance of the exact state.

A bound of zero means nothing was dropped beyond rounding. A large bound
means the answer is not trustworthy, and says so in numbers.

Canonical form is maintained with an orthogonality centre, which is what
makes the discarded weight equal to the true error of each step.
"""
from __future__ import annotations

import math
import random
from typing import Sequence

from src.quantum.linalg import svd
from src.quantum.statevector import SWAP, _check_unitary

__all__ = ["MPS"]

Gate = Sequence[Sequence[complex]]

# Singular values below this fraction of the largest are rounding noise.
# They are still counted in the discarded weight.
REL_CUTOFF = 1e-13


class MPS:
    """n qubits in |0...0>, bond dimension capped at `chi`."""

    def __init__(self, n_qubits: int, chi: int = 32):
        if isinstance(n_qubits, bool) or not isinstance(n_qubits, int):
            raise ValueError("n_qubits must be an int")
        if n_qubits < 2:
            raise ValueError("an MPS needs at least two qubits")
        if isinstance(chi, bool) or not isinstance(chi, int) or chi < 1:
            raise ValueError("chi must be a positive int")
        self.n = n_qubits
        self.chi = chi
        # tensors[i][left][phys][right]
        self.tensors = [[[[1 + 0j], [0j]]] for _ in range(n_qubits)]
        self.center = 0
        self.discarded: list[float] = []

    # -- bookkeeping -------------------------------------------------------

    @property
    def bond_dims(self) -> list[int]:
        return [len(self.tensors[i][0][0]) for i in range(self.n - 1)]

    @property
    def distance_bound(self) -> float:
        total = 0.0
        for eps in self.discarded:
            eps = min(max(eps, 0.0), 1.0)
            total += math.sqrt(max(0.0, 2.0 - 2.0 * math.sqrt(1.0 - eps)))
        return total

    def memory_amplitudes(self) -> int:
        total = 0
        for t in self.tensors:
            total += len(t) * 2 * len(t[0][0])
        return total

    def _qubit(self, q: int) -> int:
        if isinstance(q, bool) or not isinstance(q, int) or not 0 <= q < self.n:
            raise ValueError(f"qubit {q!r} is not in 0..{self.n - 1}")
        return q

    # -- gates ---------------------------------------------------------------

    def apply(self, gate: Gate, *qubits: int) -> "MPS":
        if len(qubits) == 1:
            _check_unitary(gate, 2)
            self._apply_1q(gate, self._qubit(qubits[0]))
            return self
        if len(qubits) != 2:
            raise ValueError("gates act on one or two qubits")
        a, b = self._qubit(qubits[0]), self._qubit(qubits[1])
        if a == b:
            raise ValueError("a two-qubit gate needs two different qubits")
        _check_unitary(gate, 4)
        if a > b:
            gate = _flip(gate)
            a, b = b, a
        # Route b next to a with SWAPs, apply, and route it back.
        for site in range(b - 1, a, -1):
            self._apply_adjacent(SWAP, site)
        self._apply_adjacent(gate, a)
        for site in range(a + 1, b):
            self._apply_adjacent(SWAP, site)
        return self

    def _apply_1q(self, gate: Gate, q: int) -> None:
        t = self.tensors[q]
        for left in t:
            x, y = left[0], left[1]
            left[0] = [gate[0][0] * u + gate[0][1] * v for u, v in zip(x, y)]
            left[1] = [gate[1][0] * u + gate[1][1] * v for u, v in zip(x, y)]

    def _apply_adjacent(self, gate: Gate, i: int) -> None:
        """Gate on (i, i+1), basis order |site_i site_i+1>."""
        self._move_center(i)
        a, b = self.tensors[i], self.tensors[i + 1]
        dl, dm, dr = len(a), len(b), len(b[0][0])
        theta = [[[[0j] * dr for _ in range(2)] for _ in range(2)] for _ in range(dl)]
        for l in range(dl):
            for s1 in range(2):
                row = a[l][s1]
                for m in range(dm):
                    w = row[m]
                    if w == 0:
                        continue
                    for s2 in range(2):
                        target = theta[l][s1][s2]
                        src = b[m][s2]
                        for r in range(dr):
                            target[r] += w * src[r]
        out = [[[[0j] * dr for _ in range(2)] for _ in range(2)] for _ in range(dl)]
        for l in range(dl):
            for s1 in range(2):
                for s2 in range(2):
                    g = gate[2 * s1 + s2]
                    acc = out[l][s1][s2]
                    for t1 in range(2):
                        for t2 in range(2):
                            coef = g[2 * t1 + t2]
                            if coef == 0:
                                continue
                            src = theta[l][t1][t2]
                            for r in range(dr):
                                acc[r] += coef * src[r]
        self._split(out, i, self.chi, center_right=True)

    def _split(self, theta, i: int, chi: int, center_right: bool) -> None:
        dl, dr = len(theta), len(theta[0][0][0])
        matrix = [[theta[l][s1][s2][r] for s2 in range(2) for r in range(dr)]
                  for l in range(dl) for s1 in range(2)]
        u, s, vh = svd(matrix)
        total = 0.0
        for x in s:
            total += x * x
        keep = 0
        for x in s:
            if keep < chi and x > REL_CUTOFF * s[0]:
                keep += 1
        dropped = 0.0
        for x in s[keep:]:
            dropped += x * x
        eps = dropped / total if total > 0 else 0.0
        if eps > 0.0:
            self.discarded.append(eps)
        scale = 1.0 / math.sqrt(total - dropped)
        kept = [x * scale for x in s[:keep]]
        left = [[[0j] * keep for _ in range(2)] for _ in range(dl)]
        right = [[[0j] * dr for _ in range(2)] for _ in range(keep)]
        for l in range(dl):
            for s1 in range(2):
                row = u[2 * l + s1]
                for k in range(keep):
                    left[l][s1][k] = row[k] * (1.0 if center_right else kept[k])
        for k in range(keep):
            factor = kept[k] if center_right else 1.0
            for s2 in range(2):
                for r in range(dr):
                    right[k][s2][r] = vh[k][s2 * dr + r] * factor
        self.tensors[i], self.tensors[i + 1] = left, right
        self.center = i + 1 if center_right else i

    def _move_center(self, to: int) -> None:
        while self.center < to:
            self._resplit(self.center, center_right=True)
        while self.center > to:
            self._resplit(self.center - 1, center_right=False)

    def _resplit(self, i: int, center_right: bool) -> None:
        a, b = self.tensors[i], self.tensors[i + 1]
        dl, dm, dr = len(a), len(b), len(b[0][0])
        theta = [[[[0j] * dr for _ in range(2)] for _ in range(2)] for _ in range(dl)]
        for l in range(dl):
            for s1 in range(2):
                row = a[l][s1]
                for m in range(dm):
                    w = row[m]
                    if w == 0:
                        continue
                    for s2 in range(2):
                        target = theta[l][s1][s2]
                        src = b[m][s2]
                        for r in range(dr):
                            target[r] += w * src[r]
        # Moving the centre is exact: no cap, only rounding-level cutoff.
        self._split(theta, i, max(dl, dr) * 2, center_right)

    # -- readout -------------------------------------------------------------

    def amplitude(self, index: int) -> complex:
        """Amplitude of a basis state; bit q of `index` is qubit q."""
        if isinstance(index, bool) or not isinstance(index, int) \
                or not 0 <= index < (1 << self.n):
            raise ValueError("index out of range")
        vec = [1 + 0j]
        for q, t in enumerate(self.tensors):
            s = (index >> q) & 1
            dr = len(t[0][0])
            nxt = [0j] * dr
            for l, w in enumerate(vec):
                if w == 0:
                    continue
                row = t[l][s]
                for r in range(dr):
                    nxt[r] += w * row[r]
            vec = nxt
        return vec[0]

    def sample(self, shots: int, seed: int) -> dict[int, int]:
        """Exact sampling, one qubit at a time, never forming 2**n numbers."""
        if isinstance(shots, bool) or not isinstance(shots, int) or shots < 1:
            raise ValueError("shots must be a positive int")
        self._move_center(0)
        rng = random.Random(seed)
        counts: dict[int, int] = {}
        for _ in range(shots):
            env = [1 + 0j]
            index = 0
            for q, t in enumerate(self.tensors):
                dr = len(t[0][0])
                branches = []
                weights = []
                for s in range(2):
                    vec = [0j] * dr
                    for l, w in enumerate(env):
                        if w == 0:
                            continue
                        row = t[l][s]
                        for r in range(dr):
                            vec[r] += w * row[r]
                    p = 0.0
                    for x in vec:
                        p += (x * x.conjugate()).real
                    branches.append(vec)
                    weights.append(p)
                total = weights[0] + weights[1]
                s = 0 if rng.random() * total < weights[0] else 1
                norm = math.sqrt(weights[s])
                env = [x / norm for x in branches[s]]
                index |= s << q
            counts[index] = counts.get(index, 0) + 1
        return counts


def _flip(gate: Gate) -> Gate:
    """The same two-qubit gate with its qubit order exchanged."""
    perm = (0, 2, 1, 3)
    return tuple(tuple(gate[perm[r]][perm[c]] for c in range(4)) for r in range(4))
