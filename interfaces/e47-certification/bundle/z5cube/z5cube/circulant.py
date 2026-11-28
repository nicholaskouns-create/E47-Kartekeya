"""Z5^3-translation-invariant ("circulant") operators: A[x,y] = a(x - y mod 5).
They are diagonal in the character basis with eigenvalue lambda_k = sum_d a(d) exp(-2 pi i k.d/5)."""
from math import sqrt
import numpy as np
from .characters import sites, site_index, character_table, N, SIZE

FCC_DIRECTIONS = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, -1, 0], [1, 0, -1], [0, 1, -1]])


def circulant_matrix(kernel):
    """Dense 125x125 matrix A[x,y] = kernel[x-y] from a length-125 (or (5,5,5)) kernel."""
    a = np.asarray(kernel).reshape(N, N, N)
    s = sites()
    diff = (s[:, None, :] - s[None, :, :]) % N
    return a[diff[..., 0], diff[..., 1], diff[..., 2]]


def symbol(kernel):
    """Eigenvalues lambda_k (flat, lexicographic k) of the circulant with this kernel:
    A chi_k = lambda_k chi_k."""
    return np.fft.fftn(np.asarray(kernel).reshape(N, N, N)).reshape(SIZE)


def apply_circulant(kernel, f):
    """A f via FFT (cyclic convolution)."""
    lam = symbol(kernel).reshape(N, N, N)
    out = np.fft.ifftn(lam * np.fft.fftn(np.asarray(f).reshape(N, N, N)))
    return out.reshape(SIZE)


def fcc_kernel():
    """Kernel of the periodic FCC Laplacian on Z5^3 (degree 12, displacements ±FCC_DIRECTIONS)."""
    a = np.zeros(SIZE)
    a[0] = 12
    for d in FCC_DIRECTIONS:
        for s in (1, -1):
            a[site_index(s * d)] -= 1
    return a


def fcc_laplacian():
    return circulant_matrix(fcc_kernel())


def fcc_spectrum_exact():
    """Sorted list of (value, p, q, multiplicity) with value = (p + q sqrt5)/2 (Spectral Fabric method)."""
    from collections import Counter
    lev = Counter()
    for w in sites():
        r = FCC_DIRECTIONS @ w % 5
        a = np.isin(r, [1, 4]).sum(); d = np.isin(r, [2, 3]).sum()
        lev[int(5 * (a + d)), int(d - a)] += 1
    return sorted(((p + q * sqrt(5)) / 2, p, q, c) for (p, q), c in lev.items())


def is_translation_invariant(M, tol=1e-9):
    """True iff M commutes with all three unit shifts (i.e. is diagonal in characters)."""
    X = character_table()
    Mh = X.conj() @ M @ X.T
    return float(np.abs(Mh - np.diag(np.diag(Mh))).max()) < tol
