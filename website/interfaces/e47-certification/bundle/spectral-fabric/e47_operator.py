"""E47 sparse operator D = L (x) I + I (x) B on the Z5^3 torus (125 sites) x 125-dim E47 carrier.

Standalone helper module (shareable; /workspace/shared/z5cube/ did not exist when written).
Construction mirrors, line for line, the existing definition in
  E47-Kartekeya/website/interfaces/fcc-e47-spatial-lift/fcc_e47_validation.py
  (box copy: /workspace/cern-spectral/repos/E47-Kartekeya/..., commit e9be2deefb3e)
  where D = scipy.sparse.kronsum(B, L) = L (x) I_internal + I_space (x) B.

Conventions
  sites       : itertools.product(range(5), repeat=3), index = 25*x + 5*y + z
  L           : FCC Laplacian on Z5^3, 6 directions, 12 neighbours, diag 12, off-diag -1
  C           : total spin-2^{(x)3} Casimir in the integer ladder basis (non-symmetric)
  K           : (C - 6I)(C - 30I)  (E47 selector; ker K = E47, dim 47)
  B           : K @ K  ("penalty"); spectrum b = ((c-6)(c-30))^2, c in {0,2,6,12,20,30,42}
  D           : kron(L, I125) + kron(I125, B), index = 125*site + internal
  Symmetrizer : S = diag(sqrt(metric)), metric_k = prod 1/binom(4,k_i);
                S C S^-1 is symmetric, so D_sym = (I (x) S) D (I (x) S^-1) is symmetric, same spectrum.
"""
from collections import Counter
from itertools import product
from math import comb, prod, sqrt, cos, pi

import numpy as np
from scipy import sparse

N_SIDE = 5
SITES = list(product(range(N_SIDE), repeat=3))
INDEX = {s: i for i, s in enumerate(SITES)}
DIRECTIONS = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, -1, 0], [1, 0, -1], [0, 1, -1]])
N = len(SITES)  # 125


def fcc_laplacian(dtype=np.int64):
    lap = np.zeros((N, N), dtype=dtype)
    for col, site in enumerate(SITES):
        lap[col, col] = 12
        for d in DIRECTIONS:
            for sign in (-1, 1):
                lap[INDEX[tuple((np.array(site) + sign * d) % 5)], col] = -1
    return lap


def casimir_integer():
    cas = np.zeros((N, N), dtype=np.int64)
    for col, site in enumerate(SITES):
        m = sum(site) - 6
        cas[col, col] = m * (m + 1)
        for i in range(3):
            if site[i] == 4:
                continue
            raised = list(site); raised[i] += 1
            for j in range(3):
                if raised[j]:
                    dest = raised.copy(); dest[j] -= 1
                    cas[INDEX[tuple(dest)], col] += (4 - site[i]) * raised[j]
    return cas


def selector_and_penalty():
    C = casimir_integer(); I = np.eye(N, dtype=np.int64)
    K = (C - 6 * I) @ (C - 30 * I)
    return C, K, K @ K


def metric():
    return np.array([prod(1 / comb(4, k) for k in s) for s in SITES])


def symmetrizer():
    """S = diag(sqrt(metric)); S X S^-1 is symmetric for X polynomial in C."""
    return np.sqrt(metric())


def build_D(symmetric=False):
    """Return D (CSR, float64). symmetric=True returns the similar symmetric D_sym."""
    L = fcc_laplacian().astype(float)
    _, _, B = selector_and_penalty(); B = B.astype(float)
    if symmetric:
        s = symmetrizer(); B = B * (s[:, None] / s[None, :]); B = (B + B.T) / 2
    I = sparse.identity(N, format="csr")
    D = (sparse.kron(sparse.csr_matrix(L), I) + sparse.kron(I, sparse.csr_matrix(B))).tocsr()
    D.eliminate_zeros()
    return D


# ---------------- analytic spectrum ----------------
def fcc_levels_exact():
    """Z5^3 character diagonalisation of L: wavevector w -> sum_d (2 - 2 cos(2 pi d.w / 5)).
    Exact form (p + q sqrt5)/2 with p = 5(a+d), q = d-a, a = #{d.w = +-1}, d = #{d.w = +-2} mod 5.
    Returns sorted list of (value, p, q, multiplicity)."""
    levels = Counter()
    for w in SITES:
        r = DIRECTIONS @ np.array(w) % 5
        a = int(np.isin(r, [1, 4]).sum()); d = int(np.isin(r, [2, 3]).sum())
        levels[(5 * (a + d), d - a)] += 1
    return sorted(((p + q * sqrt(5)) / 2, p, q, m) for (p, q), m in levels.items())


def fcc_character_eigenvalue(w):
    return float(sum(2 - 2 * cos(2 * pi * int(np.dot(d, w)) / 5) for d in DIRECTIONS))


CASIMIR_MULT = {0: 1, 2: 9, 6: 25, 12: 28, 20: 27, 30: 22, 42: 13}  # j(j+1): (2j+1)*mult_j


def penalty_levels():
    """Spectrum of B: b = ((c-6)(c-30))^2 with multiplicities; b=0 has multiplicity 47 (E47)."""
    out = Counter()
    for c, m in CASIMIR_MULT.items():
        out[((c - 6) * (c - 30)) ** 2] += m
    return sorted(out.items())


def analytic_spectrum():
    """Full multiset of D eigenvalues: lambda_L + b, as sorted (value, multiplicity, label) list."""
    joint = Counter()
    for lam, p, q, ml in fcc_levels_exact():
        for b, mb in penalty_levels():
            joint[(b, p, q)] += ml * mb
    rows = [(b + (p + q * sqrt(5)) / 2, m, f"{b}+({p}{q:+d}sqrt5)/2") for (b, p, q), m in joint.items()]
    return sorted(rows)


def analytic_in(lo, hi):
    return [(v, m, lab) for v, m, lab in analytic_spectrum() if lo <= v <= hi]


E47_GAP = (15 - 3 * sqrt(5)) / 2  # first nonzero FCC level, multiplicity 8 -> 8*47 = 376 in D


# ---------------- independent structure certificate (Kronecker block diagonalisation) ----------------
def kron_block_certificate(ts=(0.05, 0.1, 0.25, 0.5, 1.0, 2.0)):
    """Independent of the sparse eigensolver: diagonalise B_sym (dense 125x125), which splits
    D_sym = (+)_j (L + b_j I); each 125x125 block is diagonalised densely.  Returns the full numerical
    spectrum (15625 values) vs the analytic multiset, the kernel dimension, the gap, and the semigroup
    identity ||exp(-tD_sym) - P_ker||_2 = exp(-gamma t) evaluated with dense expm per block."""
    from scipy.linalg import expm
    L = fcc_laplacian().astype(float)
    _, _, B = selector_and_penalty()
    s = symmetrizer(); Bs = B.astype(float) * (s[:, None] / s[None, :]); Bs = (Bs + Bs.T) / 2
    b, _ = np.linalg.eigh(Bs)
    b_exact = np.repeat([v for v, m in penalty_levels()], [m for v, m in penalty_levels()]).astype(float)
    b_err = float(np.max(np.abs(np.sort(b) - b_exact)))
    lam = np.linalg.eigvalsh(L)
    lam_exact = np.repeat([v for v, *_ , m in fcc_levels_exact()], [m for *_, m in fcc_levels_exact()])
    lam_err = float(np.max(np.abs(lam - lam_exact)))
    # character check: chi_w is an eigenvector of L with eigenvalue fcc_character_eigenvalue(w)
    X = np.array(SITES)
    char_res = 0.0
    for w in SITES:
        chi = np.exp(2j * np.pi * (X @ np.array(w)) / 5) / sqrt(N)
        char_res = max(char_res, float(np.linalg.norm(L @ chi - fcc_character_eigenvalue(w) * chi)))
    full = np.sort(np.concatenate([np.linalg.eigvalsh(L + bj * np.eye(N)) for bj in b_exact]))
    full_exact = np.repeat([v for v, m, _ in analytic_spectrum()], [m for v, m, _ in analytic_spectrum()])
    full_err = float(np.max(np.abs(full - full_exact) / np.maximum(1, full_exact)))
    kernel_dim = int(np.sum(np.abs(full) < 1e-8))
    gap_num = float(full[kernel_dim])
    # semigroup: per internal eigen-block j, exp(-t(L+b_j)) minus P0 (= u0 u0^T on b_j=0 blocks)
    u0 = np.ones(N) / sqrt(N); P0 = np.outer(u0, u0)
    semi = []
    for t in ts:
        eL = expm(-t * L)
        worst = 0.0
        for bj in sorted(set(b_exact.tolist())):
            blk = np.exp(-t * bj) * eL - (P0 if bj == 0 else 0)
            worst = max(worst, float(np.linalg.norm(blk, 2)))
        semi.append({"t": t, "norm": worst, "exp_minus_gamma_t": float(np.exp(-E47_GAP * t)),
                     "rel_err": abs(worst - np.exp(-E47_GAP * t)) / np.exp(-E47_GAP * t)})
    return dict(B_spectrum_max_err=b_err, L_spectrum_max_err=lam_err, character_eigvec_max_residual=char_res,
                full_spectrum_max_rel_err=full_err, n_eigs=int(full.size), kernel_dim=kernel_dim,
                gap_numeric=gap_num, gap_exact=E47_GAP, gap_abs_err=abs(gap_num - E47_GAP),
                gap_multiplicity=int(np.sum(np.abs(full - E47_GAP) < 1e-8)), semigroup=semi,
                B_symmetrizer_asymmetry=float(np.max(np.abs(B.astype(float) * (s[:, None] / s[None, :]) -
                                                            (B.astype(float) * (s[:, None] / s[None, :])).T)) /
                                              np.max(np.abs(B))))
