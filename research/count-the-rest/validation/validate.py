"""Count the Rest: four systems, one rule. Whole = Selected + Rest, with Selected = ker(check).
Needs Python 3 and numpy. Writes results.json beside this file."""
import json
from itertools import product
from pathlib import Path
import numpy as np

checks = []
def check(name, ok): checks.append({"name": name, "pass": bool(ok)})
I2 = np.eye(2)

# 1. Two wires. S swaps them; the check I + S reads only the hum.
S = np.array([[0., 1], [1, 0]]); D = (I2 - S)/2; M = (I2 + S)/2
check("wires: (I-S)/2 and (I+S)/2 are complementary orthogonal projectors",
      all(np.array_equal(P@P, P) and np.array_equal(P, P.T) for P in (D, M)) and np.array_equal(D+M, I2) and not (D@M).any())
t = np.arange(4000)/1000
beat = sum(a*np.exp(-((t % 1 - m)**2)/(2*s*s)) for m, s, a in
           [(.2,.025,.14), (.335,.008,-.12), (.36,.009,1), (.385,.009,-.24), (.6,.045,.28)])
hum = 1000*np.sin(2*np.pi*60*t)
wires = np.array([hum + beat/2, hum - beat/2])
check("wires: heartbeat recovered under hum 1000 times larger, error below 1e-9", np.abs(wires[0]-wires[1]-beat).max() < 1e-9)
check("wires: the check I+S does not see the heartbeat", np.abs((I2+S)@np.array([beat/2, -beat/2])).max() == 0)

# 2. Memory. Hamming (7,4): column i of H is i in binary.
H = np.array([[i >> k & 1 for i in range(1, 8)] for k in range(3)])
words = [np.array(w) for w in product((0, 1), repeat=7)]
code = [w for w in words if not (H@w % 2).any()]
syn = lambda w: int((H@w % 2) @ [1, 2, 4])
check("memory: 16 of 128 words pass all three checks, 7 = 4 + 3", len(code) == 16)
healed = total = 0
for c in code:
    for i in range(7):
        w = c.copy(); w[i] ^= 1; total += 1
        w[syn(w)-1] ^= 1; healed += np.array_equal(w, c)
check("memory: 112 of 112 single breaks located and healed", healed == total == 112)
check("memory: the check reads only the damage, H(c + e) = He for all c, e",
      all(syn((c+e) % 2) == syn(e) for c in code for e in words))

# 3. Socorro. R = diag(-1, 1); the check I - R reads only the horizontal.
R = np.diag([-1., 1]); W = np.array([[1, 1], [-1, 1]])/np.sqrt(2)
check("Socorro: (I+R)/2 = diag(0,1) keeps one axis and I-R annihilates it", np.array_equal((I2+R)/2, np.diag([0, 1])) and not ((I2-R)@(I2+R)).any())
check("Socorro: the wire swap is this reflection turned 45 degrees clockwise", np.allclose(W@R@W.T, S, atol=1e-15) and np.isclose(np.linalg.det(W), 1))

# 4. E47. The check is K = (C-6I)(C-30I), in integers.
m = range(-2, 3); I5 = np.eye(5, dtype=np.int64); E = np.zeros((5, 5), np.int64); F = E.copy()
for i, k in enumerate(m):
    if k < 2:  E[i+1, i] = 2-k
    if k > -2: F[i-1, i] = 2+k
tot = lambda X: sum(np.kron(np.kron(a, b), c) for a, b, c in [(X, I5, I5), (I5, X, I5), (I5, I5, X)])
E, F, Z = tot(E), tot(F), tot(np.diag(list(m)))
C = (2*Z@Z + E@F + F@E)//2; One = np.eye(125, dtype=np.int64)
K = (C-6*One)@(C-30*One)
check("E47: K has rank 78 and kernel 47, 125 = 47 + 78", np.linalg.matrix_rank(K.astype(float)) == 78)

passed = sum(c["pass"] for c in checks)
Path(__file__).with_name("results.json").write_text(json.dumps(
    {"title": "Count the Rest", "passed": passed, "total": len(checks), "checks": checks}, indent=1) + "\n")
for c in checks: print("PASS" if c["pass"] else "FAIL", c["name"])
print(f"{passed}/{len(checks)} PASS")
raise SystemExit(0 if passed == len(checks) else 1)
