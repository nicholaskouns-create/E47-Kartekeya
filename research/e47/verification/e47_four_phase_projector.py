#!/usr/bin/env python3
"""P47 as an average of four phases. Exact integers first, then the 125 x 125 matrices.

    python3 research/e47/verification/e47_four_phase_projector.py
"""
from collections import Counter
import itertools
import numpy as np

# Exact part: sectors of V2 x V2 x V2, with total spin J, C = J(J+1) and T = C/2.
dim = Counter()
for j12 in range(5):
    for J in range(abs(j12 - 2), j12 + 3): dim[J] += 2 * J + 1
assert dict(sorted(dim.items())) == {0: 1, 1: 9, 2: 25, 3: 28, 4: 27, 5: 22, 6: 13}
T = {J: J * (J + 1) // 2 for J in dim}
IPOW = [(1, 0), (0, 1), (-1, 0), (0, -1)]                       # i^k as (re, im)
def four_phase(t):                                             # 4 x P on a sector where U = i^t
    s = [IPOW[(k * t - 3 * k) % 4] for k in range(4)]
    return sum(a for a, _ in s), sum(b for _, b in s)
assert all(four_phase(T[J]) == ((4, 0) if J in (2, 5) else (0, 0)) for J in dim)
assert sum(dim[J] for J in dim if T[J] % 4 == 3) == 47
ok = lambda n: T[2] % n == T[5] % n and all(T[J] % n != T[2] % n for J in dim if J not in (2, 5))
assert [n for n in range(1, 13) if ok(n)] == [4, 12]
print("exact: P = (I + iU - U^2 - iU^3)/4; four phases are the fewest; residue dimensions",
      {r: sum(dim[J] for J in dim if T[J] % 4 == r) for r in range(4)})

# Exact part: in descending order every partial product of (1 - x/l) lies in [0, 1].
from fractions import Fraction as F
L = [186624, 32400, 19600, 12544, 11664]
for n in range(6):
    vals = [np.prod([1 - F(x, l) for l in L[:n]]) if n else F(1) for x in [0] + L]
    assert all(0 <= v <= 1 for v in vals)

# Matrices, double precision.
m = np.arange(2, -3, -1.0); jz = np.diag(m); jp = np.diag([np.sqrt(6 - k * (k + 1)) for k in m[1:]], 1); e = np.eye(5)
tot = lambda a: np.kron(np.kron(a, e), e) + np.kron(np.kron(e, a), e) + np.kron(np.kron(e, e), a)
Z, Pp = tot(jz), tot(jp); C = Z @ Z + (Pp @ Pp.T + Pp.T @ Pp) / 2; I = np.eye(125)
w, V = np.linalg.eigh(C); U = V @ np.diag(np.exp(1j * np.pi * w / 4)) @ V.T
P = V[:, np.isin(np.round(w), (6, 30))]; P = P @ P.T
Q = (I + 1j * U - U @ U - 1j * U @ U @ U) / 4
err = {"U^4 - I": np.linalg.norm(np.linalg.matrix_power(U, 4) - I, 2), "four phases - P": np.linalg.norm(Q - P, 2)}
assert max(err.values()) < 1e-11
print("matrices:", {k: f"{v:.1e}" for k, v in err.items()}, "trace", round(np.trace(Q).real, 9))
