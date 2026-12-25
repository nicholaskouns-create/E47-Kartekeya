"""E47 as 47 PageRank systems: exact spectrum, exact blocks, explicit change of basis U.
Needs Python 3 and numpy. Writes results.json beside this file."""
import json
from pathlib import Path
import numpy as np
from fractions import Fraction as F
from math import factorial as f, sqrt

checks = []
def check(name, ok, error=None):
    checks.append({"name": name, "pass": bool(ok), **({"error": float(f"{error:.1e}")} if error is not None else {})})

SPEC = {0:1, 2:9, 6:25, 12:28, 20:27, 30:22, 42:13}          # Casimir value: multiplicity
gamma = lambda c: 1 - F(((c-6)*(c-30))**2, 99144)
d = F(15, 17)
BLOCKS = [(13,2,42),(1,2,0),(1,2,2),(1,2,20),(4,3,2),(13,3,20),(14,3,12)]  # count, pages, Casimir value

# 1. Casimir spectrum on V2 x V2 x V2, in integers
m = range(-2, 3); I = np.eye(5, dtype=np.int64)
E = np.zeros((5,5), np.int64); G = E.copy(); H = np.diag(list(m))
for i, k in enumerate(m):
    if k < 2:  E[i+1,i] = 2-k
    if k > -2: G[i-1,i] = 2+k
tot = lambda X: sum(np.kron(np.kron(a,b),c) for a,b,c in [(X,I,I),(I,X,I),(I,I,X)])
E, G, H = map(tot, (E, G, H))
C2 = 2*H@H + E@G + G@E                                       # twice the Casimir
Z = np.eye(125, dtype=np.int64)
A = Z
for c in SPEC: A = (A @ (C2 - 2*c*Z)) // 2
check("spec C = {0, 2, 6, 12, 20, 30, 42}, integers", not A.any())
P, ok = Z, True
for k in range(7):                                           # seven traces fix seven multiplicities
    ok &= int(np.trace(P)) == sum(n*(2*c)**k for c, n in SPEC.items()); P = P @ C2
check("d = (1, 9, 25, 28, 27, 22, 13) from seven traces, integers", ok)

# 2. The 47 PageRank systems, in exact fractions
spec = []; pos = sto = goo = True
for count, n, c in BLOCKS:
    r = gamma(c)
    J = [[F(1,n)]*n for _ in range(n)]
    M = [[J[i][j] + r/d*((i==j)-J[i][j]) for j in range(n)] for i in range(n)]
    B = [[d*M[i][j] + (1-d)*J[i][j] for j in range(n)] for i in range(n)]
    pos &= all(x >= 0 for row in M for x in row)
    sto &= all(sum(M[i][j] for i in range(n)) == 1 for j in range(n))
    goo &= all(B[i][j] == J[i][j] + r*((i==j)-J[i][j]) for i in range(n) for j in range(n))
    spec += count*([F(1)] + [r]*(n-1))
check("47 link matrices nonnegative, exact", pos)
check("47 link matrices column-stochastic, exact", sto)
check("dM + (1 - d)J = J + r(I - J) for every web, exact", goo)
check("all 125 eigenvalues of the webs equal those of Gamma, exact", sorted(spec) == sorted(gamma(c) for c, n in SPEC.items() for _ in range(n)))
check("47 webs, 125 pages, eigenvalue 1 exactly 47 times", len(spec) == 125 and sum(b[0] for b in BLOCKS) == 47 == spec.count(1))
check("largest damped eigenvalue modulus = 15/17 = d", max(abs(x) for x in spec if x != 1) == d)

# 3. The change of basis U, from Clebsch-Gordan coefficients
def cg(a,x,b,y,J,M):
    if x+y != M or not abs(a-b) <= J <= a+b or abs(M) > J or abs(x) > a or abs(y) > b: return 0.
    s = sum(F((-1)**k, f(k)*f(a+b-J-k)*f(a-x-k)*f(b+y-k)*f(J-b+x+k)*f(J-a-y+k))
            for k in range(a+b-J+1) if min(a-x-k, b+y-k, J-b+x+k, J-a-y+k) >= 0)
    q = F((2*J+1)*f(J+a-b)*f(J-a+b)*f(a+b-J), f(a+b+J+1)) \
        * f(J+M)*f(J-M)*f(a-x)*f(a+x)*f(b-y)*f(b+y)
    return float(s) * sqrt(q)
vec = {c: [] for c in SPEC}
for J in range(7):
    for L in range(5):
        if abs(L-2) <= J <= L+2:
            for M in range(-J, J+1):
                vec[J*(J+1)].append(np.array([cg(2,x,2,y,L,x+y)*cg(L,x+y,2,z,J,M)
                                              for x in m for y in m for z in m]))
fixed = iter(vec[6] + vec[30]); rest = {c: iter(v) for c, v in vec.items()}
U = np.zeros((125,125)); G47 = np.zeros((125,125)); J47 = np.zeros((125,125)); p = 0
for count, n, c in BLOCKS:
    h = np.array([[1/sqrt(n)]*n] + [[1/sqrt(k*(k+1))]*k + [-k/sqrt(k*(k+1))] + [0]*(n-k-1) for k in range(1,n)])
    for _ in range(count):
        W = np.array([next(fixed)] + [next(rest[c]) for _ in range(n-1)])
        U[:, p:p+n] = W.T @ h
        r = float(gamma(c)); J47[p:p+n, p:p+n] = 1/n; G47[p:p+n, p:p+n] = 1/n + r*(np.eye(n) - 1/n); p += n

j = np.diag(range(-2,3)).astype(float)
up = np.diag([sqrt(6-k*(k+1)) for k in range(-2,2)], -1)
Jx, Jy, Jz = tot((up+up.T)/2), tot((up-up.T)/2), tot(j)
C = Jx@Jx - Jy@Jy + Jz@Jz; One = np.eye(125)
K = (C-6*One)@(C-30*One); Gam = One - K@K/99144
P47 = One.copy()
for c in (0,2,12,20,42): P47 = P47 @ (C-c*One)
P47 = P47 @ ((C-30*One)/np.prod([6-c for c in (0,2,12,20,42,30)]) + (C-6*One)/np.prod([30-c for c in (0,2,12,20,42,6)]))
err = lambda X: np.linalg.norm(X, 2)
for name, e in [
    ("U is orthogonal", err(U.T@U-One)),
    ("Gamma = U (G1 + ... + G47) U^T", err(Gam-U@G47@U.T)),
    ("P47 = U (J1 + ... + J47) U^T", err(P47-U@J47@U.T)),
    ("|Gamma^n - P47| = (15/17)^n for n = 1..100", max(abs(err(np.linalg.matrix_power(Gam,n)-P47)-float(d)**n) for n in range(1,101)))]:
    check(name, e < 1e-12, e)

passed = sum(c["pass"] for c in checks)
Path(__file__).with_name("results.json").write_text(json.dumps(
    {"title": "E47 as 47 PageRank systems", "passed": passed, "total": len(checks), "checks": checks}, indent=1) + "\n")
for c in checks: print("PASS" if c["pass"] else "FAIL", c["name"], c.get("error", ""))
print(f"{passed}/{len(checks)} PASS")
raise SystemExit(0 if passed == len(checks) else 1)
