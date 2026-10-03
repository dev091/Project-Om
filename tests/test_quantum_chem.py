"""H2 from geometry to energy, each stage pinned to Szabo & Ostlund.

The published values (Modern Quantum Chemistry, Sec. 3.5.2, STO-3G,
zeta = 1.24, R = 1.4 bohr) are quoted to four decimals, so each is checked
to 5e-5. Internal identities -- variationality, the HF energy from two
different routes, particle number -- are checked to working precision.
"""

import math
import unittest

from src.quantum.chem import (
    H2,
    Molecule,
    Primitive,
    QubitHamiltonian,
    UCCDoubles,
    annihilation,
    boys0,
    creation,
    eigh_sym,
    exact_ground_energy,
    hartree_fock,
    jordan_wigner_hamiltonian,
    op_add,
    op_mul,
    pauli_rotation,
    sto3g_1s,
    vqe,
)
from src.quantum.statevector import StateVector, X, Z

PUBLISHED = {
    "S12": 0.6593, "(11|11)": 0.7746, "(22|11)": 0.5697, "(21|11)": 0.4441,
    "(21|21)": 0.2970, "h11": -1.2528, "h22": -0.4756, "mo(11|11)": 0.6746,
    "mo(22|22)": 0.6975, "mo(11|22)": 0.6636, "mo(12|12)": 0.1813,
    "eps1": -0.5782, "eps2": 0.6703, "E_HF": -1.1167, "E_FCI": -1.1373,
}


class Integrals(unittest.TestCase):
    def test_boys_function(self):
        self.assertEqual(boys0(0.0), 1.0)
        self.assertAlmostEqual(boys0(1.0), 0.5 * math.sqrt(math.pi) * math.erf(1.0), places=14)
        self.assertAlmostEqual(boys0(1e-12), 1.0, places=11)
        with self.assertRaises(ValueError):
            boys0(-1.0)

    def test_normalised_primitive_overlaps_itself_to_one(self):
        from src.quantum.chem import _overlap
        for alpha in (0.1, 1.0, 3.5):
            p = Primitive(alpha, (0.0, 0.0, 0.0))
            self.assertAlmostEqual(_overlap(p, p), 1.0, places=12)

    def test_ao_integrals_match_the_textbook(self):
        s, h, eri = H2(1.4).integrals()
        self.assertAlmostEqual(s[0][1], PUBLISHED["S12"], delta=5e-5)
        # The published contraction coefficients carry six digits, so the
        # contracted function is normalised to ~1e-6, not to machine precision.
        self.assertAlmostEqual(s[0][0], 1.0, delta=5e-6)
        self.assertNotAlmostEqual(s[0][0], 1.0, places=9)
        self.assertAlmostEqual(eri[0][0][0][0], PUBLISHED["(11|11)"], delta=5e-5)
        self.assertAlmostEqual(eri[1][1][0][0], PUBLISHED["(22|11)"], delta=5e-5)
        self.assertAlmostEqual(eri[1][0][0][0], PUBLISHED["(21|11)"], delta=5e-5)
        self.assertAlmostEqual(eri[1][0][1][0], PUBLISHED["(21|21)"], delta=5e-5)
        # Kinetic + attraction for the on-site function: -1.1204 in the text.
        self.assertAlmostEqual(h[0][0], -1.1204, delta=5e-5)
        self.assertAlmostEqual(h[0][1], h[1][0], places=12)

    def test_sto3g_refuses_a_bad_exponent(self):
        with self.assertRaises(ValueError):
            sto3g_1s((0.0, 0.0, 0.0), 0.0)
        with self.assertRaises(ValueError):
            H2(0.0)


class Eigensolver(unittest.TestCase):
    def test_diagonalises_and_orders(self):
        a = [[2.0, 1.0, 0.0], [1.0, 3.0, 1.0], [0.0, 1.0, 4.0]]
        values, vectors = eigh_sym(a)
        self.assertEqual(values, sorted(values))
        for k in range(3):
            for i in range(3):
                lhs = sum(a[i][j] * vectors[j][k] for j in range(3))
                self.assertAlmostEqual(lhs, values[k] * vectors[i][k], places=10)
        self.assertAlmostEqual(sum(values), 9.0, places=10)

    def test_refuses_non_symmetric_and_non_square(self):
        with self.assertRaises(ValueError):
            eigh_sym([[1.0, 2.0], [0.0, 1.0]])
        with self.assertRaises(ValueError):
            eigh_sym([[1.0, 2.0]])


class HartreeFockTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hf = hartree_fock(H2(1.4))

    def test_energy_and_orbital_energies_match_the_textbook(self):
        self.assertAlmostEqual(self.hf.energy, PUBLISHED["E_HF"], delta=5e-5)
        self.assertAlmostEqual(self.hf.orbital_energies[0], PUBLISHED["eps1"], delta=5e-5)
        self.assertAlmostEqual(self.hf.orbital_energies[1], PUBLISHED["eps2"], delta=5e-5)

    def test_mo_integrals_match_the_textbook(self):
        hf = self.hf
        self.assertAlmostEqual(hf.h_mo[0][0], PUBLISHED["h11"], delta=5e-5)
        self.assertAlmostEqual(hf.h_mo[1][1], PUBLISHED["h22"], delta=5e-5)
        self.assertAlmostEqual(hf.eri_mo[0][0][0][0], PUBLISHED["mo(11|11)"], delta=5e-5)
        self.assertAlmostEqual(hf.eri_mo[1][1][1][1], PUBLISHED["mo(22|22)"], delta=5e-5)
        self.assertAlmostEqual(hf.eri_mo[0][0][1][1], PUBLISHED["mo(11|22)"], delta=5e-5)
        self.assertAlmostEqual(hf.eri_mo[0][1][0][1], PUBLISHED["mo(12|12)"], delta=5e-5)
        # Off-diagonal one-electron MO integral vanishes by symmetry.
        self.assertAlmostEqual(hf.h_mo[0][1], 0.0, places=8)

    def test_closed_form_energy_agrees_with_the_scf(self):
        # E_elec = 2 h11 + (11|11) for one doubly occupied orbital.
        hf = self.hf
        self.assertAlmostEqual(hf.electronic, 2 * hf.h_mo[0][0] + hf.eri_mo[0][0][0][0],
                               places=10)
        self.assertAlmostEqual(hf.nuclear_repulsion, 1 / 1.4, places=12)

    def test_molecule_refusals(self):
        basis = (sto3g_1s((0.0, 0.0, 0.0), 1.24),)
        nuclei = (((0.0, 0.0, 0.0), 1.0),)
        for electrons in (1, 3, 0, 4):
            with self.assertRaises(ValueError):
                Molecule(nuclei=nuclei, basis=basis, electrons=electrons)


class PauliAlgebra(unittest.TestCase):
    def test_anticommutation_relations(self):
        n = 4
        for p in range(n):
            for q in range(n):
                anti = op_add(op_mul(annihilation(p, n), creation(q, n)),
                              op_mul(creation(q, n), annihilation(p, n)))
                expected = {"I" * n: 1.0} if p == q else {}
                self.assertEqual(set(anti), set(expected))
                for k, v in expected.items():
                    self.assertAlmostEqual(anti[k], v)
                same = op_add(op_mul(annihilation(p, n), annihilation(q, n)),
                              op_mul(annihilation(q, n), annihilation(p, n)))
                self.assertEqual(same, {})

    def test_pauli_products(self):
        self.assertEqual(op_mul({"X": 1}, {"Y": 1}), {"Z": 1j})
        self.assertEqual(op_mul({"Y": 1}, {"X": 1}), {"Z": -1j})
        self.assertEqual(op_mul({"XZ": 2}, {"XZ": 0.5}), {"II": 1})

    def test_index_range(self):
        with self.assertRaises(ValueError):
            annihilation(4, 4)


class QubitHamiltonianTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hf = hartree_fock(H2(1.4))
        cls.ham = jordan_wigner_hamiltonian(cls.hf)

    def test_shape(self):
        self.assertEqual(self.ham.n_qubits, 4)
        self.assertEqual(len(self.ham.terms), 14)
        self.assertEqual(set(self.ham.terms), {
            "IIIZ", "IIZI", "IIZZ", "IZII", "IZIZ", "IZZI", "XXYY", "XYYX",
            "YXXY", "YYXX", "ZIII", "ZIIZ", "ZIZI", "ZZII"})

    def test_hartree_fock_state_reproduces_the_scf_energy(self):
        state = StateVector(4).apply(X, 0).apply(X, 1)
        self.assertAlmostEqual(self.ham.expectation(state), self.hf.energy, places=10)

    def test_matrix_is_the_operator(self):
        m = self.ham.matrix()
        state = StateVector(4).apply(X, 0).apply(X, 1)
        self.assertAlmostEqual(m[3][3], self.hf.energy, places=10)
        self.assertAlmostEqual(self.ham.expectation(state), m[3][3], places=10)
        # Doubly excited determinant couples to the reference.
        self.assertAlmostEqual(abs(m[12][3]), self.hf.eri_mo[0][1][0][1], places=10)

    def test_exact_energy_matches_the_textbook_and_the_two_by_two(self):
        exact = exact_ground_energy(self.ham)
        self.assertAlmostEqual(exact, PUBLISHED["E_FCI"], delta=5e-5)
        hf = self.hf
        e1 = 2 * hf.h_mo[0][0] + hf.eri_mo[0][0][0][0]
        e2 = 2 * hf.h_mo[1][1] + hf.eri_mo[1][1][1][1]
        k = hf.eri_mo[0][1][0][1]
        closed = (e1 + e2) / 2 - math.sqrt(((e1 - e2) / 2) ** 2 + k * k)
        self.assertAlmostEqual(exact, closed + hf.nuclear_repulsion, places=10)
        self.assertLess(exact, hf.energy)

    def test_particle_number_is_conserved(self):
        number = {}
        for p in range(4):
            number = op_add(number, op_mul(creation(p, 4), annihilation(p, 4)))
        n_ham = QubitHamiltonian(4, {k: v.real for k, v in number.items()
                                     if set(k) != {"I"}},
                                 sum(v.real for k, v in number.items() if set(k) == {"I"}))
        state = StateVector(4).apply(X, 0).apply(X, 1)
        self.assertAlmostEqual(n_ham.expectation(state), 2.0, places=12)
        ground = UCCDoubles(4, (0, 1), (2, 3)).prepare(0.3)
        self.assertAlmostEqual(n_ham.expectation(ground), 2.0, places=12)

    def test_matrix_handles_a_lone_y_correctly(self):
        m = QubitHamiltonian(1, {"Y": 1.0}, 0.0).matrix()
        self.assertEqual(m, [[0j, -1j], [1j, 0j]])
        m = QubitHamiltonian(2, {"YI": 2.0}, 0.5).matrix()   # Y on qubit 0
        self.assertEqual(m[1][0], 2j)
        self.assertEqual(m[0][1], -2j)
        self.assertEqual(m[0][0], 0.5)

    def test_complex_matrix_is_refused_for_exact_energy(self):
        with self.assertRaises(ValueError):
            exact_ground_energy(QubitHamiltonian(1, {"Y": 1.0}, 0.0))

    def test_asymmetric_integrals_are_refused_at_the_map(self):
        import dataclasses
        broken = dataclasses.replace(self.hf, h_mo=[[0.0, 1.0], [0.0, 0.0]])
        with self.assertRaisesRegex(ValueError, "complex"):
            jordan_wigner_hamiltonian(broken)

    def test_linearly_dependent_basis_is_refused(self):
        with self.assertRaisesRegex(ValueError, "linearly dependent"):
            hartree_fock(H2(1e-5))


class Rotations(unittest.TestCase):
    def test_single_qubit_rotations(self):
        theta = 0.7
        s = pauli_rotation(StateVector(1), "X", theta)
        self.assertAlmostEqual(s.amps[0], math.cos(theta / 2))
        self.assertAlmostEqual(s.amps[1], -1j * math.sin(theta / 2))
        s = pauli_rotation(StateVector(1), "Y", theta)
        self.assertAlmostEqual(s.amps[0], math.cos(theta / 2))
        self.assertAlmostEqual(s.amps[1], math.sin(theta / 2))
        s = pauli_rotation(StateVector(1), "Z", theta)
        self.assertAlmostEqual(s.amps[0], math.cos(theta / 2) - 1j * math.sin(theta / 2))
        self.assertEqual(pauli_rotation(StateVector(2), "II", 1.0).amps[0], 1)

    def test_two_qubit_rotation_matches_the_generator(self):
        # exp(-i t/2 Z X) on |00>: cos(t/2)|00> - i sin(t/2)|01> (qubit 1 flips).
        t = 1.1
        s = pauli_rotation(StateVector(2), "ZX", t)
        self.assertAlmostEqual(s.amps[0], math.cos(t / 2))
        self.assertAlmostEqual(s.amps[2], -1j * math.sin(t / 2))
        s = pauli_rotation(StateVector(2), "YY", t)
        self.assertAlmostEqual(s.amps[0], math.cos(t / 2))
        self.assertAlmostEqual(s.amps[3], 1j * math.sin(t / 2))

    def test_refusals(self):
        with self.assertRaises(ValueError):
            pauli_rotation(StateVector(2), "XQ", 1.0)
        with self.assertRaises(ValueError):
            pauli_rotation(StateVector(2), "X", 1.0)


class VQETests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hf = hartree_fock(H2(1.4))
        cls.ham = jordan_wigner_hamiltonian(cls.hf)
        cls.ansatz = UCCDoubles(4, (0, 1), (2, 3))
        cls.result = vqe(cls.ham, cls.ansatz)

    def test_generator_is_eight_commuting_strings(self):
        gen = self.ansatz.generator()
        self.assertEqual(len(gen), 8)
        self.assertEqual(sorted(gen), ["XXXY", "XXYX", "XYXX", "XYYY", "YXXX",
                                       "YXYY", "YYXY", "YYYX"])
        self.assertTrue(all(abs(abs(c) - 0.125) < 1e-12 for c in gen.values()))

        def commute(a, b):
            differ = sum(1 for x, y in zip(a, b) if "I" not in (x, y) and x != y)
            return differ % 2 == 0
        keys = list(gen)
        for i, a in enumerate(keys):
            for b in keys[i + 1:]:
                self.assertTrue(commute(a, b), (a, b))

    def test_ansatz_rotates_reference_into_the_double_excitation(self):
        # exp(theta (T - T+)) |0011> = cos(theta)|0011> + sin(theta)|1100>,
        # with T|0011> = +|1100> under Jordan-Wigner (derived by hand).
        theta = 0.3
        state = self.ansatz.prepare(theta)
        self.assertAlmostEqual(state.amps[0b0011], math.cos(theta), places=12)
        self.assertAlmostEqual(state.amps[0b1100], math.sin(theta), places=12)
        self.assertAlmostEqual(sum(abs(a) ** 2 for a in state.amps), 1.0, places=12)

    def test_indices_are_validated(self):
        for bad in (((0, 1), (1, 2)), ((0, 0), (2, 3)), ((0, 1), (2, 4))):
            with self.assertRaises(ValueError):
                UCCDoubles(4, *bad)

    def test_theta_zero_is_hartree_fock(self):
        self.assertAlmostEqual(self.result.hartree_fock, self.hf.energy, places=10)

    def test_vqe_reaches_the_exact_energy(self):
        exact = exact_ground_energy(self.ham)
        self.assertAlmostEqual(self.result.energy, exact, places=9)
        self.assertAlmostEqual(self.result.energy, PUBLISHED["E_FCI"], delta=5e-5)
        # The coupling (12|12) is positive, so the ground state mixes the
        # doubly excited determinant in with a negative coefficient.
        self.assertLess(self.result.theta, -0.05)

    def test_variational_bound_holds_everywhere(self):
        exact = exact_ground_energy(self.ham)
        for theta in (-1.0, -0.3, 0.0, 0.2, 0.9):
            e = self.ham.expectation(self.ansatz.prepare(theta))
            self.assertGreaterEqual(e, exact - 1e-12)

    def test_search_is_deterministic(self):
        again = vqe(self.ham, self.ansatz)
        self.assertEqual(again, self.result)

    def test_dissociation_orders_the_methods(self):
        # Far apart, HF overestimates badly; FCI stays below it everywhere.
        for distance in (0.8, 1.4, 3.0):
            hf = hartree_fock(H2(distance))
            ham = jordan_wigner_hamiltonian(hf)
            exact = exact_ground_energy(ham)
            self.assertLess(exact, hf.energy)
            res = vqe(ham, UCCDoubles(4, (0, 1), (2, 3)))
            self.assertAlmostEqual(res.energy, exact, places=8)
        gap_near = hartree_fock(H2(1.4)).energy - exact_ground_energy(
            jordan_wigner_hamiltonian(hartree_fock(H2(1.4))))
        gap_far = hartree_fock(H2(3.0)).energy - exact_ground_energy(
            jordan_wigner_hamiltonian(hartree_fock(H2(3.0))))
        self.assertGreater(gap_far, 3 * gap_near)


if __name__ == "__main__":
    unittest.main()
