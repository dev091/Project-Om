"""H2 from its geometry to a ground-state energy on the CPU quantum simulator.

The first molecule, end to end, with nothing imported beyond the standard
library and `src.quantum.statevector`:

    nuclei at a distance R
      -> STO-3G basis (three Gaussians per hydrogen, Szabo & Ostlund App. A)
      -> overlap, kinetic, nuclear-attraction and two-electron integrals
      -> restricted Hartree-Fock by self-consistent iteration
      -> integrals in the molecular-orbital basis
      -> second-quantised Hamiltonian over four spin orbitals
      -> Jordan-Wigner map to four qubits, a sum of Pauli strings
      -> exact ground energy by diagonalising the 16 x 16 matrix
      -> VQE: a one-parameter unitary coupled-cluster circuit on the
         state-vector simulator, energy from Pauli expectations

Every stage lands on a published number before the next is trusted.
Szabo & Ostlund, *Modern Quantum Chemistry* (Dover 1996), Sec. 3.5.2 and
4.? tabulate this exact calculation -- STO-3G, zeta = 1.24, R = 1.4 bohr --
and the tests pin the integrals, the Hartree-Fock energy (-1.1167 Ha) and
the full-CI energy (-1.1373 Ha) to those values. Reproducing a textbook
result is a small step; it is the step that lets the next one be trusted.

What this is not. Two electrons in two orbitals is the smallest molecule
there is, and only s-type Gaussians are implemented, so the same code does
not reach past H2 and He-like systems. The number that moves it is p-type
integrals (Obara-Saika recursion), which open LiH (12 qubits) and H2O (14
qubits) inside the state-vector ceiling.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Sequence

from src.quantum.statevector import CNOT, H, S, StateVector, X, rz

__all__ = [
    "H2",
    "Molecule",
    "QubitHamiltonian",
    "UCCDoubles",
    "VQEResult",
    "eigh_sym",
    "exact_ground_energy",
    "hartree_fock",
    "jordan_wigner_hamiltonian",
    "pauli_rotation",
    "vqe",
]

# STO-3G for a 1s orbital: (exponent, contraction) for a Slater exponent of
# 1, with the exponent scaled by zeta**2 for the atom in question.
STO3G_1S = ((0.109818, 0.444635), (0.405771, 0.535328), (2.22766, 0.154329))
ZETA_H = 1.24  # the hydrogen exponent Szabo & Ostlund use in H2

Vec = tuple[float, float, float]


# ---------------------------------------------------------------------------
# Gaussian integrals for s-type functions (Szabo & Ostlund, Appendix A)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Primitive:
    alpha: float
    center: Vec

    @property
    def norm(self) -> float:
        return (2.0 * self.alpha / math.pi) ** 0.75


@dataclass(frozen=True)
class Contracted:
    """A fixed linear combination of normalised primitives."""

    terms: tuple[tuple[float, Primitive], ...]


def sto3g_1s(center: Vec, zeta: float) -> Contracted:
    if not zeta > 0:
        raise ValueError("a Slater exponent must be positive")
    return Contracted(tuple((coef, Primitive(d * zeta * zeta, center))
                            for d, coef in STO3G_1S))


def _dist2(a: Vec, b: Vec) -> float:
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2


def _product_center(a: Primitive, b: Primitive) -> Vec:
    p = a.alpha + b.alpha
    return tuple((a.alpha * a.center[k] + b.alpha * b.center[k]) / p
                 for k in range(3))  # type: ignore[return-value]


def boys0(t: float) -> float:
    """F0(t) = (1/2) sqrt(pi/t) erf(sqrt t); the t -> 0 limit is 1."""
    if t < 0:
        raise ValueError("the Boys argument is a squared distance")
    if t < 1e-10:
        return 1.0 - t / 3.0
    return 0.5 * math.sqrt(math.pi / t) * math.erf(math.sqrt(t))


def _overlap(a: Primitive, b: Primitive) -> float:
    p = a.alpha + b.alpha
    mu = a.alpha * b.alpha / p
    return ((math.pi / p) ** 1.5 * math.exp(-mu * _dist2(a.center, b.center))
            * a.norm * b.norm)


def _kinetic(a: Primitive, b: Primitive) -> float:
    p = a.alpha + b.alpha
    mu = a.alpha * b.alpha / p
    d = _dist2(a.center, b.center)
    return (mu * (3.0 - 2.0 * mu * d) * (math.pi / p) ** 1.5 * math.exp(-mu * d)
            * a.norm * b.norm)


def _nuclear(a: Primitive, b: Primitive, nucleus: Vec, charge: float) -> float:
    p = a.alpha + b.alpha
    mu = a.alpha * b.alpha / p
    centre = _product_center(a, b)
    return (-2.0 * math.pi / p * charge * math.exp(-mu * _dist2(a.center, b.center))
            * boys0(p * _dist2(centre, nucleus)) * a.norm * b.norm)


def _eri(a: Primitive, b: Primitive, c: Primitive, d: Primitive) -> float:
    """(ab|cd) in chemists' notation: electron 1 in a,b; electron 2 in c,d."""
    p, q = a.alpha + b.alpha, c.alpha + d.alpha
    pc, qc = _product_center(a, b), _product_center(c, d)
    return (2.0 * math.pi ** 2.5 / (p * q * math.sqrt(p + q))
            * math.exp(-a.alpha * b.alpha / p * _dist2(a.center, b.center)
                       - c.alpha * d.alpha / q * _dist2(c.center, d.center))
            * boys0(p * q / (p + q) * _dist2(pc, qc))
            * a.norm * b.norm * c.norm * d.norm)


def _contract(fn, *functions: Contracted, **kw) -> float:
    def rec(k: int, coef: float, prims: list[Primitive]) -> float:
        if k == len(functions):
            return coef * fn(*prims, **kw)
        total = 0.0
        for c, prim in functions[k].terms:
            total += rec(k + 1, coef * c, prims + [prim])
        return total
    return rec(0, 1.0, [])


# ---------------------------------------------------------------------------
# The molecule and its Hartree-Fock solution
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Molecule:
    nuclei: tuple[tuple[Vec, float], ...]  # (position in bohr, charge)
    basis: tuple[Contracted, ...]
    electrons: int

    def __post_init__(self) -> None:
        if self.electrons < 2 or self.electrons % 2:
            raise ValueError("restricted Hartree-Fock needs an even number of "
                             "electrons, at least two")
        if self.electrons // 2 > len(self.basis):
            raise ValueError("more electron pairs than basis functions")

    @property
    def nuclear_repulsion(self) -> float:
        total = 0.0
        for i, (ri, zi) in enumerate(self.nuclei):
            for rj, zj in self.nuclei[i + 1:]:
                total += zi * zj / math.sqrt(_dist2(ri, rj))
        return total

    def integrals(self):
        n = len(self.basis)
        s = [[_contract(_overlap, a, b) for b in self.basis] for a in self.basis]
        hcore = [[0.0] * n for _ in range(n)]
        for i, a in enumerate(self.basis):
            for j, b in enumerate(self.basis):
                value = _contract(_kinetic, a, b)
                for position, charge in self.nuclei:
                    value += _contract(_nuclear, a, b, nucleus=position,
                                       charge=charge)
                hcore[i][j] = value
        eri = [[[[_contract(_eri, a, b, c, d) for d in self.basis]
                 for c in self.basis] for b in self.basis] for a in self.basis]
        return s, hcore, eri


def H2(distance: float, zeta: float = ZETA_H) -> Molecule:
    if not distance > 0:
        raise ValueError("the bond length must be positive")
    a: Vec = (0.0, 0.0, 0.0)
    b: Vec = (0.0, 0.0, distance)
    return Molecule(nuclei=((a, 1.0), (b, 1.0)),
                    basis=(sto3g_1s(a, zeta), sto3g_1s(b, zeta)), electrons=2)


def eigh_sym(a: Sequence[Sequence[float]], tol: float = 1e-14,
             max_sweeps: int = 100) -> tuple[list[float], list[list[float]]]:
    """Eigenvalues ascending and eigenvectors as columns, by cyclic Jacobi.

    Real symmetric input only; the asymmetry is checked, not assumed, since
    a Hamiltonian that came out complex would mean the Jordan-Wigner map
    was wrong rather than a matrix that needs a different solver.
    """
    n = len(a)
    m = [[float(a[i][j]) for j in range(n)] for i in range(n)]
    for i in range(n):
        if len(a[i]) != n:
            raise ValueError("eigh_sym needs a square matrix")
        for j in range(i):
            if abs(m[i][j] - m[j][i]) > 1e-10 * max(1.0, abs(m[i][j])):
                raise ValueError("eigh_sym needs a symmetric matrix")
    v = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for _ in range(max_sweeps):
        off = 0.0
        for i in range(n):
            for j in range(i + 1, n):
                off += m[i][j] * m[i][j]
        if off <= tol * tol:
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if abs(m[p][q]) <= tol * 1e-3:
                    continue
                theta = (m[q][q] - m[p][p]) / (2.0 * m[p][q])
                t = (1.0 if theta >= 0 else -1.0) / (abs(theta) + math.sqrt(theta * theta + 1.0))
                c = 1.0 / math.sqrt(t * t + 1.0)
                s = t * c
                for k in range(n):
                    mkp, mkq = m[k][p], m[k][q]
                    m[k][p], m[k][q] = c * mkp - s * mkq, s * mkp + c * mkq
                for k in range(n):
                    mpk, mqk = m[p][k], m[q][k]
                    m[p][k], m[q][k] = c * mpk - s * mqk, s * mpk + c * mqk
                for k in range(n):
                    vkp, vkq = v[k][p], v[k][q]
                    v[k][p], v[k][q] = c * vkp - s * vkq, s * vkp + c * vkq
    else:
        raise ArithmeticError("Jacobi eigensolver did not converge")
    order = sorted(range(n), key=lambda k: m[k][k])
    values = [m[k][k] for k in order]
    vectors = [[v[i][k] for k in order] for i in range(n)]
    return values, vectors


@dataclass(frozen=True)
class HartreeFock:
    energy: float                 # total, nuclear repulsion included
    electronic: float
    orbitals: list[list[float]]   # C, columns are MOs, ascending energy
    orbital_energies: list[float]
    iterations: int
    h_mo: list[list[float]]       # one-electron integrals in the MO basis
    eri_mo: list                  # (ij|kl) in the MO basis
    nuclear_repulsion: float


def hartree_fock(mol: Molecule, tol: float = 1e-10, max_iter: int = 100
                 ) -> HartreeFock:
    n = len(mol.basis)
    s, hcore, eri = mol.integrals()
    # Symmetric orthogonalisation X = S^(-1/2).
    s_vals, s_vecs = eigh_sym(s)
    if min(s_vals) <= 1e-8:
        raise ValueError("the basis is linearly dependent")
    x = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            total = 0.0
            for k in range(n):
                total += s_vecs[i][k] * s_vecs[j][k] / math.sqrt(s_vals[k])
            x[i][j] = total

    def fock(density):
        f = [row[:] for row in hcore]
        for i in range(n):
            for j in range(n):
                g = 0.0
                for k in range(n):
                    for l in range(n):
                        g += density[k][l] * (eri[i][j][l][k] - 0.5 * eri[i][k][l][j])
                f[i][j] += g
        return f

    occupied = mol.electrons // 2
    density = [[0.0] * n for _ in range(n)]
    energy = 0.0
    orbitals: list[list[float]] = []
    orbital_energies: list[float] = []
    for iteration in range(1, max_iter + 1):
        f = fock(density)
        fx = [[sum(x[k][i] * f[k][l] * x[l][j] for k in range(n) for l in range(n))
               for j in range(n)] for i in range(n)]
        orbital_energies, cx = eigh_sym(fx)
        orbitals = [[sum(x[i][k] * cx[k][j] for k in range(n)) for j in range(n)]
                    for i in range(n)]
        new_density = [[2.0 * sum(orbitals[i][a] * orbitals[j][a]
                                  for a in range(occupied))
                        for j in range(n)] for i in range(n)]
        # The energy is reported with the Fock matrix of the new density,
        # so a converged step reports a self-consistent number.
        f_new = fock(new_density)
        new_energy = 0.0
        for i in range(n):
            for j in range(n):
                new_energy += 0.5 * new_density[i][j] * (hcore[i][j] + f_new[i][j])
        shift = 0.0
        for i in range(n):
            for j in range(n):
                shift = max(shift, abs(new_density[i][j] - density[i][j]))
        density = new_density
        converged = abs(new_energy - energy) < tol and shift < math.sqrt(tol)
        energy = new_energy
        if converged:
            break
    else:
        raise ArithmeticError("SCF did not converge")

    c = orbitals
    h_mo = [[sum(c[k][i] * hcore[k][l] * c[l][j] for k in range(n) for l in range(n))
             for j in range(n)] for i in range(n)]
    eri_mo = [[[[0.0] * n for _ in range(n)] for _ in range(n)] for _ in range(n)]
    for i in range(n):
        for j in range(n):
            for k in range(n):
                for l in range(n):
                    total = 0.0
                    for a in range(n):
                        for b in range(n):
                            for cc in range(n):
                                for d in range(n):
                                    total += (c[a][i] * c[b][j] * c[cc][k] * c[d][l]
                                              * eri[a][b][cc][d])
                    eri_mo[i][j][k][l] = total
    return HartreeFock(
        energy=energy + mol.nuclear_repulsion, electronic=energy, orbitals=c,
        orbital_energies=orbital_energies, iterations=iteration, h_mo=h_mo,
        eri_mo=eri_mo, nuclear_repulsion=mol.nuclear_repulsion)


# ---------------------------------------------------------------------------
# Pauli algebra and the Jordan-Wigner map
# ---------------------------------------------------------------------------

_MUL = {
    ("I", "I"): (1, "I"), ("I", "X"): (1, "X"), ("I", "Y"): (1, "Y"), ("I", "Z"): (1, "Z"),
    ("X", "I"): (1, "X"), ("Y", "I"): (1, "Y"), ("Z", "I"): (1, "Z"),
    ("X", "X"): (1, "I"), ("Y", "Y"): (1, "I"), ("Z", "Z"): (1, "I"),
    ("X", "Y"): (1j, "Z"), ("Y", "Z"): (1j, "X"), ("Z", "X"): (1j, "Y"),
    ("Y", "X"): (-1j, "Z"), ("Z", "Y"): (-1j, "X"), ("X", "Z"): (-1j, "Y"),
}

Operator = dict[str, complex]


def op_mul(a: Operator, b: Operator) -> Operator:
    out: Operator = {}
    for pa, ca in a.items():
        for pb, cb in b.items():
            phase, chars = 1 + 0j, []
            for x, y in zip(pa, pb):
                f, ch = _MUL[(x, y)]
                phase *= f
                chars.append(ch)
            key = "".join(chars)
            out[key] = out.get(key, 0j) + phase * ca * cb
    return {k: v for k, v in out.items() if abs(v) > 1e-14}


def op_add(a: Operator, b: Operator, scale: complex = 1) -> Operator:
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, 0j) + scale * v
    return {k: v for k, v in out.items() if abs(v) > 1e-14}


def annihilation(p: int, n: int) -> Operator:
    """a_p under Jordan-Wigner: Z on every qubit below p, (X + iY)/2 on p."""
    if not 0 <= p < n:
        raise ValueError("spin orbital out of range")
    pre, post = "Z" * p, "I" * (n - p - 1)
    return {pre + "X" + post: 0.5, pre + "Y" + post: 0.5j}


def creation(p: int, n: int) -> Operator:
    return {k: v.conjugate() for k, v in annihilation(p, n).items()}


@dataclass(frozen=True)
class QubitHamiltonian:
    """Real coefficients on Pauli strings, plus the constant (nuclear) term."""

    n_qubits: int
    terms: dict[str, float]
    constant: float

    def matrix(self) -> list[list[complex]]:
        """Dense 2**n x 2**n matrix, little-endian like StateVector."""
        dim = 1 << self.n_qubits
        out = [[0j] * dim for _ in range(dim)]
        for pauli, coef in self.terms.items():
            for col in range(dim):
                row, phase = col, 1 + 0j
                for q, ch in enumerate(pauli):
                    bit = (col >> q) & 1
                    if ch in "XY":
                        row ^= 1 << q
                    if ch == "Y":
                        phase *= 1j if bit == 0 else -1j
                    elif ch == "Z" and bit:
                        phase = -phase
                out[row][col] += coef * phase
        for i in range(dim):
            out[i][i] += self.constant
        return out

    def expectation(self, state: StateVector) -> float:
        total = self.constant
        for pauli, coef in self.terms.items():
            total += coef * state.expectation(pauli)
        return total


def jordan_wigner_hamiltonian(hf: HartreeFock) -> QubitHamiltonian:
    """H = sum h_pq a+_p a_q + 1/2 sum (pr|qs) a+_p a+_q a_s a_r over spin orbitals.

    Spin orbital 2i is MO i with spin up, 2i+1 with spin down. The
    one-electron and two-electron parts carry spin deltas; nothing else
    distinguishes the spins, so the Hamiltonian commutes with S_z.
    """
    n_mo = len(hf.h_mo)
    n = 2 * n_mo
    ops: Operator = {}
    for p in range(n):
        for q in range(n):
            if p % 2 != q % 2:
                continue
            h = hf.h_mo[p // 2][q // 2]
            if abs(h) < 1e-14:
                continue
            ops = op_add(ops, op_mul(creation(p, n), annihilation(q, n)), h)
    for p in range(n):
        for q in range(n):
            for r in range(n):
                for s in range(n):
                    if p % 2 != r % 2 or q % 2 != s % 2:
                        continue
                    g = 0.5 * hf.eri_mo[p // 2][r // 2][q // 2][s // 2]
                    if abs(g) < 1e-14:
                        continue
                    term = op_mul(op_mul(creation(p, n), creation(q, n)),
                                  op_mul(annihilation(s, n), annihilation(r, n)))
                    ops = op_add(ops, term, g)
    terms: dict[str, float] = {}
    constant = hf.nuclear_repulsion
    for pauli, coef in ops.items():
        if abs(coef.imag) > 1e-12:
            raise ValueError(f"complex coefficient on {pauli}: the map is wrong")
        if set(pauli) == {"I"}:
            constant += coef.real
        else:
            terms[pauli] = coef.real
    return QubitHamiltonian(n_qubits=n, terms=terms, constant=constant)


def exact_ground_energy(ham: QubitHamiltonian) -> float:
    """Lowest eigenvalue. The matrix must be real: a molecular Hamiltonian
    with real orbitals is, and a complex entry means a mapping error."""
    real = []
    for row in ham.matrix():
        for value in row:
            if abs(value.imag) > 1e-12:
                raise ValueError("the Hamiltonian matrix is not real")
        real.append([value.real for value in row])
    values, _ = eigh_sym(real)
    return values[0]


# ---------------------------------------------------------------------------
# VQE on the state-vector simulator
# ---------------------------------------------------------------------------

S_DAG = ((1, 0), (0, -1j))


def pauli_rotation(state: StateVector, pauli: str, angle: float) -> StateVector:
    """Apply exp(-i angle/2 P) for a Pauli string P, with the usual circuit.

    Each X is turned into Z by H, each Y by S-dagger then H; a CNOT ladder
    collects the parity on the last active qubit; rz(angle) there; undo.
    """
    if len(pauli) != state.n or any(ch not in "IXYZ" for ch in pauli):
        raise ValueError("pauli must match the state's qubit count")
    active = [q for q, ch in enumerate(pauli) if ch != "I"]
    if not active:
        return state
    for q in active:
        if pauli[q] == "X":
            state.apply(H, q)
        elif pauli[q] == "Y":
            state.apply(S_DAG, q).apply(H, q)
    for a, b in zip(active, active[1:]):
        state.apply(CNOT, a, b)
    state.apply(rz(angle), active[-1])
    for a, b in reversed(list(zip(active, active[1:]))):
        state.apply(CNOT, a, b)
    for q in active:
        if pauli[q] == "X":
            state.apply(H, q)
        elif pauli[q] == "Y":
            state.apply(H, q).apply(S, q)
    return state


@dataclass(frozen=True)
class UCCDoubles:
    """One double excitation a+_r a+_s a_q a_p - h.c., as Pauli rotations.

    With four distinct spin orbitals the eight Pauli strings of the
    generator commute, so the exponential is exactly the product of the
    eight rotations; a test checks the commutation rather than the code
    re-checking what the indices already guarantee.
    """

    n_qubits: int
    occupied: tuple[int, int]
    virtual: tuple[int, int]

    def __post_init__(self) -> None:
        indices = (*self.occupied, *self.virtual)
        if len(set(indices)) != 4:
            raise ValueError("a double excitation needs four distinct spin orbitals")
        if any(not 0 <= k < self.n_qubits for k in indices):
            raise ValueError("spin orbital out of range")

    def generator(self) -> dict[str, float]:
        """G = i sum c_k P_k with real c_k; returns the c_k."""
        n = self.n_qubits
        p, q = self.occupied
        r, s = self.virtual
        excite = op_mul(op_mul(creation(r, n), creation(s, n)),
                        op_mul(annihilation(q, n), annihilation(p, n)))
        anti = op_add(excite, {k: v.conjugate() for k, v in excite.items()}, -1)
        # excite - excite^dagger is anti-Hermitian, so every coefficient is
        # purely imaginary; only the imaginary part is carried.
        return {pauli: coef.imag for pauli, coef in anti.items()}

    def prepare(self, theta: float) -> StateVector:
        state = StateVector(self.n_qubits)
        for q in self.occupied:
            state.apply(X, q)
        # exp(theta * G) with G = i sum c_k P_k  ==  prod exp(i theta c_k P_k)
        # == prod exp(-i (-2 theta c_k)/2 P_k).
        for pauli, c in self.generator().items():
            pauli_rotation(state, pauli, -2.0 * theta * c)
        return state


@dataclass(frozen=True)
class VQEResult:
    energy: float
    theta: float
    evaluations: int
    hartree_fock: float   # the energy at theta = 0, on the same circuit


def vqe(ham: QubitHamiltonian, ansatz: UCCDoubles, lo: float = -math.pi / 2,
        hi: float = math.pi / 2, tol: float = 1e-9) -> VQEResult:
    """Golden-section minimisation of the one-parameter energy.

    Deterministic by construction: no random restarts, no gradient noise.
    A coarse scan first, so a second shallow minimum cannot trap the search.
    """
    count = 0

    def energy(theta: float) -> float:
        nonlocal count
        count += 1
        return ham.expectation(ansatz.prepare(theta))

    e_hf = energy(0.0)
    grid = [lo + (hi - lo) * k / 24 for k in range(25)]
    best = min(grid, key=energy)
    step = (hi - lo) / 24
    a, b = best - step, best + step
    phi = (math.sqrt(5.0) - 1.0) / 2.0
    c, d = b - phi * (b - a), a + phi * (b - a)
    fc, fd = energy(c), energy(d)
    while b - a > tol:
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - phi * (b - a)
            fc = energy(c)
        else:
            a, c, fc = c, d, fd
            d = a + phi * (b - a)
            fd = energy(d)
    theta = (a + b) / 2.0
    return VQEResult(energy=energy(theta), theta=theta, evaluations=count,
                     hartree_fock=e_hf)


def main(argv: list[str] | None = None) -> int:
    import argparse
    parser = argparse.ArgumentParser(prog="python -m src.quantum.chem")
    parser.add_argument("--distance", type=float, default=1.4,
                        help="H-H distance in bohr (default 1.4)")
    args = parser.parse_args(argv)
    mol = H2(args.distance)
    hf = hartree_fock(mol)
    ham = jordan_wigner_hamiltonian(hf)
    exact = exact_ground_energy(ham)
    result = vqe(ham, UCCDoubles(ham.n_qubits, (0, 1), (2, 3)))
    print(f"H2, STO-3G, R = {args.distance:g} bohr")
    print(f"  Hartree-Fock      {hf.energy:+.6f} Ha  ({hf.iterations} SCF iterations)")
    print(f"  exact (FCI)       {exact:+.6f} Ha  ({len(ham.terms)} Pauli terms, "
          f"{ham.n_qubits} qubits)")
    print(f"  VQE (UCC doubles) {result.energy:+.6f} Ha  theta = {result.theta:+.6f}, "
          f"{result.evaluations} energy evaluations")
    print(f"  VQE - exact       {result.energy - exact:+.2e} Ha")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
