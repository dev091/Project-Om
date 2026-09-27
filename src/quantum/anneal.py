"""Quantum-inspired optimisation on a CPU, measured against its classical twin.

Simulated quantum annealing (SQA) runs the path-integral picture of a
quantum annealer: P coupled replicas ("Trotter slices") of the problem, tied
together by a coupling that stands in for a transverse field Gamma. As Gamma
falls, the replicas are forced to agree, and the hope is that they tunnel
through tall, thin barriers that trap a classical annealer.

**Whether it helps is not assumed.** It is known to help on some landscapes
and not others (Frontier: published results go both ways, instance class by
instance class). So this module also ships simulated annealing (SA) and a
benchmark with **constructed ground truth**, and
`src/quantum/improve.py` compares them at an equal budget under the same
sealed-holdout discipline as the drift-detector loop.

Ground truth by construction -- planted frustrated loops (Hen et al., 2015):
choose a hidden configuration t, draw random cycles on a periodic grid, make
every bond on a cycle satisfied by t except one. Each loop is then
minimised by t (a frustrated loop cannot do better than one broken bond), so
the sum is minimised by t, and the ground energy is known exactly without
search. `brute_force` checks the construction on small instances.

Budget fairness: one "spin update" is one Metropolis proposal. SA with S
sweeps over n spins spends S*n; SQA with P slices and S sweeps spends
S*n*P. Candidates are compared at the same total.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Sequence

__all__ = [
    "Ising",
    "Replicas",
    "SA",
    "SQA",
    "brute_force",
    "planted_instance",
]


@dataclass(frozen=True)
class Ising:
    """E(s) = -sum_{i<j} J_ij s_i s_j over the listed bonds, s_i in {-1, +1}.

    `ground_energy` is known by construction for planted instances and is
    `None` otherwise -- an unknown optimum is never recorded as a number.
    """

    n: int
    bonds: tuple[tuple[int, int, int], ...]  # (i, j, J) with integer J
    ground_energy: int | None = None

    def neighbours(self) -> list[list[tuple[int, int]]]:
        out: list[list[tuple[int, int]]] = [[] for _ in range(self.n)]
        for i, j, w in self.bonds:
            out[i].append((j, w))
            out[j].append((i, w))
        return out

    def energy(self, spins: Sequence[int]) -> int:
        e = 0
        for i, j, w in self.bonds:
            e -= w * spins[i] * spins[j]
        return e


def planted_instance(side: int, loops: int, seed: int) -> Ising:
    """Frustrated loops on a periodic side x side grid, ground energy known."""
    if isinstance(side, bool) or not isinstance(side, int) or side < 3:
        raise ValueError("side must be an int >= 3")
    if isinstance(loops, bool) or not isinstance(loops, int) or loops < 1:
        raise ValueError("loops must be a positive int")
    rng = random.Random(seed)
    n = side * side
    hidden = [1 if rng.random() < 0.5 else -1 for _ in range(n)]

    def step(v: int) -> int:
        r, c = divmod(v, side)
        k = int(rng.random() * 4)
        if k == 0:
            r = (r + 1) % side
        elif k == 1:
            r = (r - 1) % side
        elif k == 2:
            c = (c + 1) % side
        else:
            c = (c - 1) % side
        return r * side + c

    weights: dict[tuple[int, int], int] = {}
    ground = 0
    made = 0
    while made < loops:
        # Random walk until it revisits a site; the revisited stretch is a cycle.
        start = int(rng.random() * n)
        path = [start]
        seen = {start: 0}
        while True:
            nxt = step(path[-1])
            if nxt in seen:
                cycle = path[seen[nxt]:]
                break
            seen[nxt] = len(path)
            path.append(nxt)
        if len(cycle) < 4:  # a back-step or too short to be a real loop
            continue
        edges = [(cycle[k], cycle[(k + 1) % len(cycle)]) for k in range(len(cycle))]
        broken = int(rng.random() * len(edges))
        for k, (a, b) in enumerate(edges):
            # Satisfied by `hidden` means J * t_a * t_b > 0.
            sign = -1 if k == broken else 1
            key = (a, b) if a < b else (b, a)
            weights[key] = weights.get(key, 0) + sign * hidden[a] * hidden[b]
        ground -= len(edges) - 2
        made += 1
    bonds = tuple((i, j, w) for (i, j), w in sorted(weights.items()) if w != 0)
    instance = Ising(n=n, bonds=bonds, ground_energy=ground)
    if instance.energy(hidden) != ground:
        raise AssertionError("planted configuration does not reach its energy")
    return instance


def brute_force(instance: Ising) -> int:
    """Exact minimum by Gray-code enumeration. For checking, n <= 24."""
    n = instance.n
    if n > 24:
        raise ValueError("brute force is for checking small instances only")
    nb = instance.neighbours()
    spins = [-1] * n
    e = instance.energy(spins)
    best = e
    for k in range(1, 1 << n):
        i = (k & -k).bit_length() - 1
        local = 0
        for j, w in nb[i]:
            local += w * spins[j]
        e += 2 * spins[i] * local
        spins[i] = -spins[i]
        if e < best:
            best = e
    return best


def _accept(dlog: float, rng: random.Random) -> bool:
    """Heat-bath (Glauber) acceptance: flip with probability 1/(1+e^-dlog).

    Not Metropolis. Metropolis accepts every zero-cost move with certainty,
    and with sites visited in a fixed order that makes the dynamics
    non-ergodic: a domain wall created at one site is pushed deterministically
    to the end of the sweep and annihilated on the next. Measured here before
    the change -- an 8-slice free spin gave replica correlation 0.98 against
    an exact 0.930 -- and it is the reason both annealers use this rule, so
    the only difference between them is the replica coupling.
    """
    if dlog > 40.0:
        return True
    if dlog < -40.0:
        return False
    return rng.random() * (1.0 + math.exp(-dlog)) < 1.0


def _positive_int(value: int, label: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{label} must be a positive int")


@dataclass(frozen=True)
class SA:
    """Simulated annealing, geometric inverse-temperature schedule."""

    sweeps: int
    beta0: float = 0.1
    beta1: float = 3.0

    family = "sa"

    def __post_init__(self) -> None:
        _positive_int(self.sweeps, "sweeps")
        if not 0 < self.beta0 <= self.beta1:
            raise ValueError("inverse temperatures must be positive and rising")

    @property
    def name(self) -> str:
        return f"sa(sweeps={self.sweeps},b={self.beta0:g}->{self.beta1:g})"

    @property
    def spec(self) -> dict:
        return {"family": "sa", "sweeps": self.sweeps,
                "beta0": self.beta0, "beta1": self.beta1}

    def updates(self, n: int) -> int:
        return self.sweeps * n

    def run(self, instance: Ising, seed: int) -> int:
        rng = random.Random(seed)
        n, nb = instance.n, instance.neighbours()
        spins = [1 if rng.random() < 0.5 else -1 for _ in range(n)]
        e = instance.energy(spins)
        best = e
        ratio = (self.beta1 / self.beta0) ** (1.0 / max(1, self.sweeps - 1))
        beta = self.beta0
        for _ in range(self.sweeps):
            for i in range(n):
                local = 0
                for j, w in nb[i]:
                    local += w * spins[j]
                delta = 2 * spins[i] * local
                if _accept(-beta * delta, rng):
                    spins[i] = -spins[i]
                    e += delta
                    if e < best:
                        best = e
            beta *= ratio
        return best


@dataclass(frozen=True)
class SQA:
    """Path-integral simulated quantum annealing at fixed temperature.

    Weight of a configuration {s_i^k}: exp(-(beta/P) sum_k E(s^k)
    + Jperp sum_k sum_i s_i^k s_i^{k+1}), Jperp = 0.5 ln coth(beta Gamma / P),
    periodic in k. Gamma falls linearly from gamma0 to gamma1.
    """

    slices: int
    sweeps: int
    beta: float = 3.0
    gamma0: float = 3.0
    gamma1: float = 0.01

    family = "sqa"

    def __post_init__(self) -> None:
        _positive_int(self.sweeps, "sweeps")
        _positive_int(self.slices, "slices")
        if self.slices < 2:
            raise ValueError("a path integral needs at least two slices")
        if not self.beta > 0:
            raise ValueError("beta must be positive")
        if not self.gamma0 >= self.gamma1 > 0:
            raise ValueError("the transverse field must fall and stay positive")

    @property
    def name(self) -> str:
        return (f"sqa(P={self.slices},sweeps={self.sweeps},beta={self.beta:g},"
                f"G={self.gamma0:g}->{self.gamma1:g})")

    @property
    def spec(self) -> dict:
        return {"family": "sqa", "slices": self.slices, "sweeps": self.sweeps,
                "beta": self.beta, "gamma0": self.gamma0, "gamma1": self.gamma1}

    def updates(self, n: int) -> int:
        return self.sweeps * n * self.slices

    def run(self, instance: Ising, seed: int) -> int:
        return self.anneal(instance, seed)[0]

    def anneal(self, instance: Ising, seed: int) -> tuple[int, list[list[int]]]:
        """Best energy seen, and the final replicas (for physics checks)."""
        p = self.slices

        def jperp(sweep: int) -> float:
            frac = sweep / max(1, self.sweeps - 1)
            gamma = self.gamma0 + (self.gamma1 - self.gamma0) * frac
            return 0.5 * math.log(1.0 / math.tanh(self.beta * gamma / p))

        return _replica_anneal(instance, seed, p, self.sweeps, self.beta, jperp)


@dataclass(frozen=True)
class Replicas:
    """SQA with the replica coupling switched off: the classical control.

    P independent samplers at inverse temperature beta/P, best energy of
    any replica kept, same budget as SQA with the same P and sweeps. If SQA
    cannot beat this, its gain came from running several replicas, not from
    the transverse-field coupling that makes it "quantum-inspired". Added
    after exactly that was measured on non-holdout instances: coupled,
    anti-coupled and uncoupled replicas scored 53, 53 and 54 of 80.
    """

    slices: int
    sweeps: int
    beta: float = 3.0

    family = "replicas"

    def __post_init__(self) -> None:
        _positive_int(self.sweeps, "sweeps")
        _positive_int(self.slices, "slices")
        if self.slices < 2:
            raise ValueError("replicas means at least two")
        if not self.beta > 0:
            raise ValueError("beta must be positive")

    @property
    def name(self) -> str:
        return f"replicas(P={self.slices},sweeps={self.sweeps},beta={self.beta:g})"

    @property
    def spec(self) -> dict:
        return {"family": "replicas", "slices": self.slices,
                "sweeps": self.sweeps, "beta": self.beta}

    def updates(self, n: int) -> int:
        return self.sweeps * n * self.slices

    def run(self, instance: Ising, seed: int) -> int:
        return self.anneal(instance, seed)[0]

    def anneal(self, instance: Ising, seed: int) -> tuple[int, list[list[int]]]:
        # The same loop as SQA, coupling held at zero: any difference between
        # the two is the coupling and nothing else.
        return _replica_anneal(instance, seed, self.slices, self.sweeps,
                               self.beta, lambda sweep: 0.0)


def _replica_anneal(instance: Ising, seed: int, p: int, sweeps: int,
                    beta: float, jperp_at) -> tuple[int, list[list[int]]]:
    """P replicas at inverse temperature beta/P, coupled by jperp_at(sweep).

    Log-weight: -(beta/P) sum_k E(s^k) + Jperp sum_k sum_i s_i^k s_i^{k+1},
    periodic in k.
    """
    rng = random.Random(seed)
    n, nb = instance.n, instance.neighbours()
    reps = [[1 if rng.random() < 0.5 else -1 for _ in range(n)]
            for _ in range(p)]
    energies = [instance.energy(r) for r in reps]
    best = min(energies)
    scale = beta / p
    for sweep in range(sweeps):
        jperp = jperp_at(sweep)
        for k in range(p):
            spins = reps[k]
            up, down = reps[(k + 1) % p], reps[(k - 1) % p]
            for i in range(n):
                local = 0
                for j, w in nb[i]:
                    local += w * spins[j]
                delta = 2 * spins[i] * local
                # Change in log-weight if s_i^k flips.
                dlog = -scale * delta - 2.0 * jperp * spins[i] * (up[i] + down[i])
                if _accept(dlog, rng):
                    spins[i] = -spins[i]
                    energies[k] += delta
                    if energies[k] < best:
                        best = energies[k]
    return best, reps
