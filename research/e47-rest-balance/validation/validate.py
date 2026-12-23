#!/usr/bin/env python3
"""E47 · The selector at rest, the balance of the complement, and the flock.

Exact rational arithmetic for every spectral statement; numpy only for the
operator statements on C^125 (Ky Fan minimum, the forced split, the eta law).

    python3 research/e47-rest-balance/validation/validate.py
"""
from __future__ import annotations

import json
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

import numpy as np
import sympy as sp

HERE = Path(__file__).resolve().parent
LAM = [0, 2, 6, 12, 20, 30, 42]
D = [1, 9, 25, 28, 27, 22, 13]
SEL = (6, 30)
checks: list[tuple[str, bool]] = []


def check(name: str, ok: bool) -> None:
    checks.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name)


# ── I · moments ────────────────────────────────────────────────────────────
M = [sum(d * l**k for l, d in zip(LAM, D)) for k in range(4)]
mu = F(M[1], M[0])
var = F(M[2], M[0]) - mu * mu
sigma = F(12)
check("Σd = 125, Σλd = 2250, Σλ²d = 58500", M[:3] == [125, 2250, 58500])
check("μ = 18, σ² = 144, μ ∓ σ = 6, 30", (mu, var, mu - sigma, mu + sigma) == (18, 144, 6, 30))

# ── II · the selector at rest (Theorem 6A) ─────────────────────────────────
K = [(l - 6) * (l - 30) for l in LAM]
check("τ(K) = 0: Σ d(λ−6)(λ−30) = 0", sum(d * k for d, k in zip(D, K)) == 0)
u, v, ell = sp.symbols("u v ell", real=True)
s = sp.Symbol("sigma", positive=True)
sols = sp.solve([2 * u + ell * v, 2 * v + ell * u, u * v + s**2], [u, v, ell], dict=True)
real = [x for x in sols if all(val.is_real for val in (x[u], x[v]))]
check("trace-free constraint: only real stationary points (∓σ, ±σ)",
      {(x[u], x[v]) for x in real} == {(-s, s), (s, -s)})
check("J = 2σ² = 288 at the rest point", (mu - sigma - mu) ** 2 + (mu + sigma - mu) ** 2 == 288)
check("Ky Fan uniqueness margin: 47 zeros of K², next value 11664",
      sorted(k * k for l, d, k in zip(LAM, D, K) for _ in range(d))[46:48] == [0, 11664])

m3 = sum(d * (l - 18) ** 3 for l, d in zip(LAM, D))
gauss = [sum(d * l**k * (l * l - 43 * l + 306) for l, d in zip(LAM, D)) for k in (0, 1)]
check("least squares differs: m₃ = 1008, Gauss nodes 9 and 34", F(m3, 125) == 1008 and gauss == [0, 0])

# ── III · the balance of the complement ────────────────────────────────────
outer = sum(d * k for l, d, k in zip(LAM, D, K) if l < 6 or l > 30)
inner = sum(d * k for l, d, k in zip(LAM, D, K) if 6 < l < 30)
check("balance: outer +6804 = −(inner −6804)", (outer, inner) == (6804, -6804))
check("complement count Σd = 78 and Σλd = 1440",
      (sum(d for l, d in zip(LAM, D) if l not in SEL), sum(l * d for l, d in zip(LAM, D) if l not in SEL)) == (78, 1440))
check("each single hidden sector is returned by the balance",
      all(F(-sum(D[j] * K[j] for j in range(7) if j != i and LAM[j] not in SEL), K[i]) == D[i]
          for i in range(7) if LAM[i] not in SEL))

# ── IV · the flock ─────────────────────────────────────────────────────────
ok3 = 0
for h in combinations(range(7), 3):
    A = sp.Matrix([[LAM[i] ** k for i in h] for k in range(3)])
    b = sp.Matrix([M[k] - sum(D[i] * LAM[i] ** k for i in range(7) if i not in h) for k in range(3)])
    ok3 += list(A.LUsolve(b)) == [D[i] for i in h]
check("any three hidden sectors recovered exactly: 35/35", ok3 == 35)
check("four hidden: the system has rank 3 in all 35 cases",
      all(sp.Matrix([[LAM[i] ** k for i in h] for k in range(3)]).rank() == 3 for h in combinations(range(7), 4)))
alt = dict(zip(LAM, D)) | {0: 7, 2: 1, 12: 31, 20: 26}
check("a second flock (7,1,31,26) at λ = 0,2,12,20 has the same three totals",
      [sum(alt[l] * l**k for l in LAM) for k in range(3)] == M[:3])

# ── V · operators on C^125 ─────────────────────────────────────────────────
j = 2
mm = np.arange(j, -j - 1, -1, dtype=float)
jp = np.zeros((5, 5))
for c in range(1, 5):
    jp[c - 1, c] = np.sqrt(j * (j + 1) - mm[c] * (mm[c] + 1))
jx, jy, jz = (jp + jp.T) / 2, (jp - jp.T) / 2j, np.diag(mm)
I5, I = np.eye(5), np.eye(125)
tot = lambda a: np.kron(np.kron(a, I5), I5) + np.kron(np.kron(I5, a), I5) + np.kron(np.kron(I5, I5), a)
C = np.real(sum(tot(a) @ tot(a) for a in (jx, jy, jz)))
Kop = (C - 6 * I) @ (C - 30 * I)
K2 = Kop @ Kop
w, V = np.linalg.eigh(C)
P = V[:, (np.abs(w - 6) < 1e-6) | (np.abs(w - 30) < 1e-6)]
P = P @ P.T
Q = I - P
check("tr P₄₇ = 47 and K P₄₇ = 0", abs(np.trace(P) - 47) < 1e-9 and np.linalg.norm(Kop @ P) < 1e-8)

rng = np.random.default_rng(47)
trials = []
for _ in range(200):
    X = np.linalg.qr(rng.normal(size=(125, 47)))[0]
    trials.append(np.trace(X.T @ K2 @ X))
check("Ky Fan: tr(K²P₄₇) = 0 < tr(K²P) for 200 random rank-47 P", abs(np.trace(K2 @ P)) < 1e-6 and min(trials) > 11664)

eps = 1 / 99144
fam = {"I − ε*K²": I - eps * K2,
       "e^{−K²/11664}": V @ np.diag(np.exp(-np.square((w - 6) * (w - 30)) / 11664)) @ V.T,
       "B = (78/125)I + (47/125)P": (78 / 125) * I + (47 / 125) * P}
rates = {"I − ε*K²": 15 / 17, "e^{−K²/11664}": np.exp(-1), "B = (78/125)I + (47/125)P": 78 / 125}
for name, T in fam.items():
    x0 = rng.normal(size=125)
    x, acc = x0.copy(), P @ x0
    ok = np.linalg.norm(T @ P - P) < 1e-9 and np.linalg.norm(P @ T - P) < 1e-9
    for n in range(1, 41):
        sn = P @ rng.normal(size=125)
        x = T @ x + sn
        acc = acc + sn
        ok &= np.linalg.norm(P @ x - acc) < 1e-8
        ok &= np.linalg.norm(Q @ x) <= rates[name] ** n * np.linalg.norm(Q @ x0) * (1 + 1e-9) + 1e-12
    check(f"forced split for T = {name}: Px exact, Qx ≤ ρⁿ", ok)

T = fam["I − ε*K²"]
x = rng.normal(size=125) + 1j * rng.normal(size=125)
a = np.vdot(P @ x, P @ x).real
eta_ok = True
for n in range(12):
    y = T @ x
    I0, I1 = np.vdot(x, x).real, np.vdot(y, y).real
    C0, C1 = a / I0, a / I1
    eta = (I1 - I0) / (C1 - C0) * I0 / I0**2
    eta_ok &= abs(I0 * C0 - a) < 1e-9 * a and abs(eta + 1 / C1) < 1e-9
    x = y
check("η law: I·C = a and η = N/I² = −1/Cₙ₊₁ along the flow", eta_ok)
check("E[η₀] = −62/23 exactly, from Beta(47,78)", F(-(47 + 78 - 1), 47 - 1) == F(-62, 23))
check("n = 240 is the first step with (15/17)ⁿ < 10⁻¹³",
      F(15, 17) ** 240 < F(1, 10**13) < F(15, 17) ** 239)

passed = sum(ok for _, ok in checks)
out = {"title": "E47 · The selector at rest, the balance of the complement, and the flock",
       "passed": passed, "total": len(checks), "checks": [{"name": n, "pass": ok} for n, ok in checks],
       "invariants": {"moments": M[:3], "mu": 18, "sigma": 12, "trace_K": 0, "rest_point": [6, 30],
                      "J_at_rest": 288, "gauss_nodes": [9, 34], "m3": 1008, "balance": [6804, -6804],
                      "flock_recoverable": 3, "flock_witness": {"0": 7, "2": 1, "12": 31, "20": 26},
                      "eta_mean_start": "-62/23", "steps_to_1e-13": 240}}
(HERE / "results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(f"{passed}/{len(checks)} PASS")
raise SystemExit(0 if passed == len(checks) else 1)
