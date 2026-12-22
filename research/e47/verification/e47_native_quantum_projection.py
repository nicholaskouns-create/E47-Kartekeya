"""E47 as an explicit quantum circuit: exact bit tests, the Clebsch-Gordan basis change,
and an end-to-end compiled circuit checked against the 125 x 125 projector.

  python3 e47_native_quantum_projection.py            arithmetic, basis change, polynomial test (NumPy)
  python3 e47_native_quantum_projection.py --compile  also synthesise and count gates (Qiskit)
"""
import itertools, sys
from fractions import Fraction as Fr
from math import factorial, sqrt
import numpy as np

SPINS, INV = range(7), {2, 5}
DIM = {0: 1, 1: 9, 2: 25, 3: 28, 4: 27, 5: 22, 6: 13}

# ---------- 1. exact bit tests (integers only) ----------
for J in SPINS:
    k = J * (J + 1) // 2                       # C/2, the five-bit phase of W = exp(2 pi i C / 64)
    assert (k & 3 == 3) == (J in INV)          # last two bits are 11 exactly on the kernel
    a, b, c = J >> 2 & 1, J >> 1 & 1, J & 1
    assert ((a ^ b) & (b ^ c)) == (J in INV)   # the bits of J alternate exactly on the kernel
print("PASS  last two of the five phase bits are 11 exactly on J = 2, 5")
print("PASS  (a xor b) and (b xor c) on the three bits of J is the kernel flag: one Toffoli")
bent = [((x & 1) & (x >> 1 & 1)) ^ ((x >> 2 & 1) & (x >> 3 & 1)) for x in range(128)]
assert sum(bent) == 48
wts = set()
for f in itertools.product([0, 1], repeat=6):  # one AND of affine forms plus an affine form, 3 generic variables + constants
    v = [((f[0] ^ (x & 1)) & (f[1] ^ (x >> 1 & 1))) ^ (f[2] & x & 1) ^ (f[3] & (x >> 1 & 1)) ^ (f[4] & (x >> 2 & 1)) ^ f[5] for x in range(128)]
    wts.add(sum(v))
assert wts == {32, 64, 96}
print("PASS  x0x1 xor x2x3 marks 48 of 128 labels: 47 kernel states + 1 unused; two Toffolis, and one cannot (weights 32, 64, 96)")

# ---------- 2. Clebsch-Gordan basis change ----------
def cg(j1, m1, j2, m2, J, M):
    if m1 + m2 != M or not abs(j1 - j2) <= J <= j1 + j2 or abs(M) > J: return 0.0
    f = factorial
    pre = Fr((2*J+1) * f(J+j1-j2) * f(J-j1+j2) * f(j1+j2-J), f(j1+j2+J+1)) * f(J+M)*f(J-M)*f(j1-m1)*f(j1+m1)*f(j2-m2)*f(j2+m2)
    s = Fr(0)
    for k in range(0, j1 + j2 - J + 1):
        d = [k, j1+j2-J-k, j1-m1-k, j2+m2-k, J-j2+m1+k, J-j1-m2+k]
        if min(d) >= 0: s += Fr((-1)**k, int(np.prod([f(t) for t in d], dtype=object)))
    return sqrt(pre) * float(s)

R = range(-2, 3); prod = [(a, b, c) for a in R for b in R for c in R]
lab = [(J, L, M) for J in SPINS for L in range(5) if abs(L-2) <= J <= L+2 for M in range(-J, J+1)]
S1 = {(L, m, a, b): cg(2, a, 2, b, L, m) for L in range(5) for m in range(-L, L+1) for a in R for b in R}
S = np.array([[S1.get((L, a+b, a, b), 0.0) * (cg(L, a+b, 2, c, J, M) if abs(a+b) <= L else 0.0) for a, b, c in prod] for J, L, M in lab])
def spin(j):
    m = np.arange(-j, j+1.); up = np.diag(np.sqrt(j*(j+1) - m[:-1]*(m[:-1]+1)), -1)
    return np.diag(m), up, up.T
I5 = np.eye(5); tot = [sum(np.kron(np.kron(*(o if i == k else I5 for k in (0, 1))), o if i == 2 else I5) for i in range(3)) for o in spin(2)]
C = tot[0]@tot[0] + (tot[1]@tot[2] + tot[2]@tot[1]) / 2
Cd = np.diag([J*(J+1.) for J, _, _ in lab])
K = (C - 6*np.eye(125)) @ (C - 30*np.eye(125)); w, v = np.linalg.eigh(C); P = v[:, (abs(w-6) < .1) | (abs(w-30) < .1)]; P = P @ P.T
print("basis change  |S S^T - I| = %.1e   |S C S^T - diag J(J+1)| = %.1e" % (abs(S@S.T - np.eye(125)).max(), abs(S@C@S.T - Cd).max()))
assert abs(S@S.T - np.eye(125)).max() < 1e-12 and abs(S@C@S.T - Cd).max() < 1e-11
tri = lambda n: n*(n-1)//2
g1 = sum(tri(sum(1 for a in R for b in R if a+b == m)) for m in range(-4, 5))
g2 = sum(tri(sum(1 for c in R if abs(M-c) <= L)) for L in range(5) for M in range(-L-2, L+3))
print("two-level rotations: first coupling %d, second coupling %d, total %d (generic 125 x 125: %d)" % (g1, g2, g1+g2, tri(125)))

# ---------- 3. polynomial tests ----------
x = np.linspace(0, 42, 420001); p = x*(x-2)*(x-12)*(x-20)*(x-31)*(x-42)/1814400
print("six-factor polynomial on [0, 42]: max |p| = %.3f at C = %.2f" % (abs(p).max(), x[abs(p).argmax()]))
z = np.exp(1j*np.linspace(0, 2*np.pi, 400001)); q = (1 + 1j*z - z**2 - 1j*z**3)/4
print("four-phase polynomial on the whole unit circle: max |p| = %.12f" % abs(q).max()); assert abs(q).max() < 1 + 1e-12

# one-ancilla realisation: complete (P, Q) with |P|^2 + |Q|^2 = 1, then peel one rotation per controlled U
Pc = np.array([1, 1j, -1, -1j]) / 4
ac = -np.convolve(Pc, np.conj(Pc[::-1])); ac[3] += 1
r = np.roots(ac[::-1]); r = r[np.argsort(abs(r))]
on = r[abs(abs(r) - 1) < 1e-4]; ins = [t for t in r if abs(t) < 1 - 1e-4]; keep = list(ins)
on = on[np.argsort(np.angle(on))]; keep += [np.exp(1j*np.angle(on[i:i+2].sum())) for i in range(0, len(on), 2)]
Qc = np.poly(keep)[::-1]; Qc = Qc * sqrt((1 - (abs(Pc)**2).sum()) / (abs(Qc)**2).sum())
A = np.array([Pc, Qc]); rot = []
for d in (3, 2, 1, 0):
    s = A[:, d]; n = np.linalg.norm(s); G = np.array([[s[0], -np.conj(s[1])], [s[1], np.conj(s[0])]]) / n     # G maps e0 to the top column
    A = G.conj().T @ A; rot.append(G)
    if d: A[0] = np.append(A[0][1:], 0)                                 # remove one power of U from branch 0
last = A[:, 0]; U = np.linalg.eigh(C)[1]; U = U @ np.diag(np.exp(1j*np.pi*np.round(w)/4)) @ U.T
rng = np.random.default_rng(47); psi = rng.normal(size=125) + 1j*rng.normal(size=125); psi /= np.linalg.norm(psi)
st = np.outer(last, psi)
for i, G in enumerate(reversed(rot)):
    if i: st[0] = U @ st[0]
    st = G @ st
e = np.linalg.norm(st[0] - P @ psi); print("one ancilla, three controlled U: |branch 0 - P47 psi| = %.1e, norm kept to %.1e" % (e, abs(np.linalg.norm(st) - 1)))
assert e < 1e-6

# ---------- 4. compiled circuit ----------
if "--compile" in sys.argv:
    import qiskit
    from qiskit import QuantumCircuit, transpile
    from qiskit.circuit.library import UnitaryGate
    from qiskit.quantum_info import Statevector
    kern = [i for i, l in enumerate(lab) if l[0] in INV]; rest = [i for i in range(125) if i not in set(kern)]
    s1 = [x for x in range(128) if bent[x]]; s0 = [x for x in range(128) if not bent[x]]
    B = np.zeros((128, 128)); 
    for x, i in zip(s1, kern): B[x, :125] = S[i]
    for x, i in zip(s0, rest): B[x, :125] = S[i]
    for x, j in zip([s1[47]] + s0[78:], range(125, 128)): B[x, j] = 1
    assert abs(B@B.T - np.eye(128)).max() < 1e-12
    b = QuantumCircuit(8); b.append(UnitaryGate(B), range(7)); b.x(7); b.ccx(0, 1, 7); b.ccx(2, 3, 7); b.append(UnitaryGate(B.T), range(7))
    f = QuantumCircuit(8); f.x(7); f.ccx(0, 1, 7); f.ccx(2, 3, 7)
    f = transpile(f, basis_gates=["u", "cx"], optimization_level=1, seed_transpiler=47); print("Qiskit", qiskit.__version__, "| flag alone:", dict(f.count_ops()), "depth", f.depth())
    line = [[i, i+1] for i in range(7)] + [[i+1, i] for i in range(7)]
    for name, cm in (("all-to-all", None), ("nearest-neighbour line", line)):
        t = transpile(b, basis_gates=["u", "cx"], coupling_map=cm, initial_layout=range(8), optimization_level=1, seed_transpiler=47)
        o = t.count_ops(); perm = t.layout.final_index_layout() if t.layout else list(range(8))
        v0 = np.zeros(256, complex); v0[:125] = psi
        out = Statevector(v0).evolve(t).data
        idx = np.array([sum(((y >> k) & 1) << perm[k] for k in range(8)) for y in range(256)]); out = out[idx]
        want = np.zeros(256, complex); want[:125] = P@psi; want[128:253] = psi - P@psi
        ph = np.vdot(want, out); err = np.linalg.norm(out*np.conj(ph)/abs(ph) - want)
        print("%-24s CNOT %d  one-qubit %d  depth %d  | compiled circuit - target | = %.1e" % (name, o["cx"], o["u"], t.depth(), err), flush=True); assert err < 1e-7
print("ALL PASS")
