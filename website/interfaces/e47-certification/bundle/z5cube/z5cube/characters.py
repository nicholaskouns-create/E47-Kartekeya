"""Character table and unitary Fourier transform on Z5^3."""
import itertools
import numpy as np

N, D = 5, 3
SIZE = N ** D  # 125


def sites():
    """(125,3) int array of sites, lexicographic itertools.product order."""
    return np.array(list(itertools.product(range(N), repeat=D)), dtype=int)


def site_index(x):
    """Flat index of site x=(x1,x2,x3): 25*x1 + 5*x2 + x3 (mod 5)."""
    x = np.asarray(x) % N
    return int(x[0] * 25 + x[1] * 5 + x[2])


def character_table():
    """X[k, x] = chi_k(x) = 125^(-1/2) exp(2 pi i k.x / 5); unitary 125x125, rows=k, cols=x."""
    s = sites()
    return np.exp(2j * np.pi * (s @ s.T) / N) / np.sqrt(SIZE)


def to_characters(f):
    """Coefficients c_k = <chi_k, f> = sum_x conj(chi_k(x)) f(x). Input: length-125 flat (or (5,5,5));
    output: flat length-125 in the same lexicographic k order. Unitary (Parseval holds)."""
    a = np.asarray(f).reshape(N, N, N)
    return np.fft.fftn(a, norm="ortho").reshape(SIZE)


def from_characters(c):
    """Inverse of to_characters: f(x) = sum_k c_k chi_k(x)."""
    return np.fft.ifftn(np.asarray(c).reshape(N, N, N), norm="ortho").reshape(SIZE)
