"""Complex SVD in the standard library: one-sided Jacobi (Hestenes).

Chosen over faster methods because it is short enough to check by eye and
accurate to working precision: each rotation makes one pair of columns
exactly orthogonal, and a sweep repeats until no pair is off by more than
`tol` relative to its norms. Matrices here are at most a few dozen on a side
(2 x bond dimension), where clarity costs little.
"""
from __future__ import annotations

import math

__all__ = ["svd"]

Matrix = list[list[complex]]


def svd(a: Matrix, tol: float = 1e-14, max_sweeps: int = 100
        ) -> tuple[Matrix, list[float], Matrix]:
    """Return (U, s, Vh) with a = U diag(s) Vh, s descending.

    U is m x k, Vh is k x n, k = min(m, n). Columns of U belonging to zero
    singular values are left zero; callers truncate them away.
    """
    m = len(a)
    if m == 0 or any(len(row) != len(a[0]) for row in a) or not a[0]:
        raise ValueError("svd needs a non-empty rectangular matrix")
    n = len(a[0])
    if n > m:
        # Hestenes orthogonalises columns; a wide matrix is done transposed.
        u, s, vh = svd(_conj_transpose(a), tol, max_sweeps)
        return _conj_transpose(vh), s, _conj_transpose(u)

    cols = [[complex(a[i][j]) for i in range(m)] for j in range(n)]
    v = [[1 + 0j if i == j else 0j for i in range(n)] for j in range(n)]
    # Pairs whose overlap is rounding noise against the whole matrix are
    # left alone; chasing them never converges.
    scale = 0.0
    for col in cols:
        for x in col:
            scale += (x * x.conjugate()).real
    floor = scale * 1e-28

    for _ in range(max_sweeps):
        rotated = False
        for i in range(n - 1):
            for j in range(i + 1, n):
                ci, cj = cols[i], cols[j]
                alpha = beta = 0.0
                gamma = 0j
                for x, y in zip(ci, cj):
                    alpha += (x * x.conjugate()).real
                    beta += (y * y.conjugate()).real
                    gamma += x.conjugate() * y
                g = abs(gamma)
                if g <= floor or g <= tol * math.sqrt(alpha * beta):
                    continue
                rotated = True
                phase = gamma / g
                zeta = (beta - alpha) / (2.0 * g)
                t = (1.0 if zeta >= 0 else -1.0) / (abs(zeta) + math.sqrt(1.0 + zeta * zeta))
                c = 1.0 / math.sqrt(1.0 + t * t)
                s = c * t
                inv = phase.conjugate()
                for vecs in (cols, v):
                    vi, vj = vecs[i], vecs[j]
                    for k in range(len(vi)):
                        x, y = vi[k], vj[k] * inv
                        vi[k] = c * x - s * y
                        vj[k] = s * x + c * y
        if not rotated:
            break
    else:
        raise ArithmeticError("Jacobi SVD did not converge")

    norms = []
    for col in cols:
        total = 0.0
        for x in col:
            total += (x * x.conjugate()).real
        norms.append(math.sqrt(total))
    order = sorted(range(n), key=lambda k: -norms[k])
    s_out = [norms[k] for k in order]
    u_out = [[0j] * n for _ in range(m)]
    vh_out = [[0j] * n for _ in range(n)]
    for new, old in enumerate(order):
        sigma = norms[old]
        for r in range(m):
            u_out[r][new] = cols[old][r] / sigma if sigma > 0 else 0j
        for c_ in range(n):
            vh_out[new][c_] = v[old][c_].conjugate()
    return u_out, s_out, vh_out


def _conj_transpose(a: Matrix) -> Matrix:
    return [[complex(a[i][j]).conjugate() for i in range(len(a))]
            for j in range(len(a[0]))]

