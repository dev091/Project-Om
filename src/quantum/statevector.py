"""Exact state-vector simulation of qubits on a CPU, in the standard library.

What this is: every amplitude of an n-qubit state, updated gate by gate. The
answer is exact to floating point. The cost is 2**n complex numbers --
16 bytes each -- so memory, not cleverness, sets the ceiling:

    n = 20  ->  16 MiB      n = 25  ->  512 MiB      n = 30  ->  16 GiB

That exponential is the reason quantum hardware is interesting at all. No
CPU trick removes it for a *generic* circuit; `src/quantum/mps.py` removes it
for circuits whose entanglement stays low, which is a different and
narrower claim.

Qubit q is bit q of the basis index (little-endian): index 0b01 has qubit 0
set and qubit 1 clear.
"""
from __future__ import annotations

import cmath
import math
import random
from typing import Sequence

__all__ = [
    "BYTES_PER_AMPLITUDE",
    "CNOT",
    "CZ",
    "H",
    "I2",
    "S",
    "SWAP",
    "StateVector",
    "T",
    "X",
    "Y",
    "Z",
    "memory_bytes",
    "rx",
    "ry",
    "rz",
]

BYTES_PER_AMPLITUDE = 16
DEFAULT_MAX_QUBITS = 22

Matrix = Sequence[Sequence[complex]]

_R = 1 / math.sqrt(2)
I2 = ((1, 0), (0, 1))
H = ((_R, _R), (_R, -_R))
X = ((0, 1), (1, 0))
Y = ((0, -1j), (1j, 0))
Z = ((1, 0), (0, -1))
S = ((1, 0), (0, 1j))
T = ((1, 0), (0, cmath.exp(1j * math.pi / 4)))
# Two-qubit gates act on (first, second) with basis order |first second>:
# row/column index = 2 * bit(first) + bit(second).
CNOT = ((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1), (0, 0, 1, 0))
CZ = ((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, -1))
SWAP = ((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))


def rx(theta: float) -> Matrix:
    c, s = math.cos(theta / 2), math.sin(theta / 2)
    return ((c, -1j * s), (-1j * s, c))


def ry(theta: float) -> Matrix:
    c, s = math.cos(theta / 2), math.sin(theta / 2)
    return ((c, -s), (s, c))


def rz(theta: float) -> Matrix:
    return ((cmath.exp(-0.5j * theta), 0), (0, cmath.exp(0.5j * theta)))


def memory_bytes(n_qubits: int) -> int:
    return BYTES_PER_AMPLITUDE * (1 << n_qubits)


def _check_unitary(m: Matrix, size: int) -> None:
    if len(m) != size or any(len(row) != size for row in m):
        raise ValueError(f"expected a {size}x{size} matrix")
    for i in range(size):
        for j in range(size):
            dot = 0j
            for k in range(size):
                dot += complex(m[k][i]).conjugate() * complex(m[k][j])
            if abs(dot - (1 if i == j else 0)) > 1e-9:
                raise ValueError("gate is not unitary")


class StateVector:
    """All 2**n amplitudes, starting in |0...0>."""

    def __init__(self, n_qubits: int, max_qubits: int = DEFAULT_MAX_QUBITS):
        if isinstance(n_qubits, bool) or not isinstance(n_qubits, int):
            raise ValueError("n_qubits must be an int")
        if n_qubits < 1:
            raise ValueError("a state needs at least one qubit")
        if n_qubits > max_qubits:
            raise ValueError(
                f"{n_qubits} qubits needs {memory_bytes(n_qubits)} bytes of "
                f"amplitudes; the declared ceiling is {max_qubits} qubits. "
                "Raise max_qubits deliberately, or use the MPS simulator if "
                "the circuit's entanglement stays low")
        self.n = n_qubits
        self.amps: list[complex] = [0j] * (1 << n_qubits)
        self.amps[0] = 1 + 0j

    def _qubit(self, q: int) -> int:
        if isinstance(q, bool) or not isinstance(q, int) or not 0 <= q < self.n:
            raise ValueError(f"qubit {q!r} is not in 0..{self.n - 1}")
        return q

    def apply(self, gate: Matrix, *qubits: int) -> "StateVector":
        if len(qubits) == 1:
            return self._apply_1q(gate, self._qubit(qubits[0]))
        if len(qubits) == 2:
            a, b = self._qubit(qubits[0]), self._qubit(qubits[1])
            if a == b:
                raise ValueError("a two-qubit gate needs two different qubits")
            return self._apply_2q(gate, a, b)
        raise ValueError("gates act on one or two qubits")

    def _apply_1q(self, gate: Matrix, q: int) -> "StateVector":
        _check_unitary(gate, 2)
        (a, b), (c, d) = gate
        bit = 1 << q
        amps = self.amps
        for i in range(len(amps)):
            if i & bit:
                continue
            x, y = amps[i], amps[i | bit]
            amps[i] = a * x + b * y
            amps[i | bit] = c * x + d * y
        return self

    def _apply_2q(self, gate: Matrix, first: int, second: int) -> "StateVector":
        _check_unitary(gate, 4)
        fb, sb = 1 << first, 1 << second
        amps = self.amps
        for i in range(len(amps)):
            if i & fb or i & sb:
                continue
            idx = (i, i | sb, i | fb, i | fb | sb)
            old = [amps[k] for k in idx]
            for r in range(4):
                row = gate[r]
                amps[idx[r]] = (row[0] * old[0] + row[1] * old[1]
                                + row[2] * old[2] + row[3] * old[3])
        return self

    def probabilities(self) -> list[float]:
        return [abs(a) ** 2 for a in self.amps]

    def norm(self) -> float:
        total = 0.0
        for a in self.amps:
            total += abs(a) ** 2
        return math.sqrt(total)

    def sample(self, shots: int, seed: int) -> dict[int, int]:
        """Measure all qubits `shots` times. Seeded, so reproducible."""
        if isinstance(shots, bool) or not isinstance(shots, int) or shots < 1:
            raise ValueError("shots must be a positive int")
        rng = random.Random(seed)
        cumulative: list[float] = []
        running = 0.0
        for p in self.probabilities():
            running += p
            cumulative.append(running)
        counts: dict[int, int] = {}
        for _ in range(shots):
            u = rng.random() * running
            lo, hi = 0, len(cumulative) - 1
            while lo < hi:
                mid = (lo + hi) // 2
                if cumulative[mid] > u:
                    hi = mid
                else:
                    lo = mid + 1
            counts[lo] = counts.get(lo, 0) + 1
        return counts

    def expectation(self, pauli: str) -> float:
        """<psi|P|psi> for a Pauli string; character q acts on qubit q."""
        if len(pauli) != self.n or any(ch not in "IXYZ" for ch in pauli):
            raise ValueError(f"pauli must be {self.n} characters from IXYZ")
        total = 0j
        for i, amp in enumerate(self.amps):
            if amp == 0:
                continue
            j, phase = i, 1 + 0j
            for q, ch in enumerate(pauli):
                bit = (i >> q) & 1
                if ch in "XY":
                    j ^= 1 << q
                if ch == "Y":
                    phase *= 1j if bit == 0 else -1j
                elif ch == "Z" and bit:
                    phase = -phase
            total += self.amps[j].conjugate() * phase * amp
        return total.real
