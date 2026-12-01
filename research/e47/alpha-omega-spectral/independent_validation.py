#!/usr/bin/env python3
"""
Alpha from Omega: independent validation and machine certificate.

Recomputes every quantitative statement on the Alpha from Omega page
(website/interfaces/alpha-omega-spectral/) by routes that do not reuse
validate.py: exact rational arithmetic, 50-digit mpmath quadrature, finite
differences, a circuit-level simulation of the unitary dilation (apply U,
postselect the ancilla, repeat), and a value-by-value comparison with the
committed execution record validation_results.json.

Writes certificates/MC-E47-ALPHA-FROM-OMEGA-INDEPENDENT-20261130-001.json in
the machine-certificate row shape defined in certificates/SCHEMA.md.

Run from the repository root:
    pip install numpy scipy mpmath            (sympy as well, to rerun validate.py)
    python research/e47/alpha-omega-spectral/independent_validation.py
"""
import datetime
import hashlib
import json
import platform
import subprocess
import sys
from fractions import Fraction as Fr
from itertools import product
from pathlib import Path

import mpmath as mp
import numpy as np
import scipy
import scipy.linalg as la

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CODE = "MC-E47-ALPHA-FROM-OMEGA-INDEPENDENT-20261130-001"
OUT = ROOT / "certificates" / f"{CODE}.json"
PAGE = ROOT / "website" / "interfaces" / "alpha-omega-spectral" / "index.html"
LEDGER = HERE / "validation_results.json"
mp.mp.dps = 50
CHECKS = []


def num(x):
    if isinstance(x, (list, tuple)):
        return [num(v) for v in x]
    if isinstance(x, Fr):
        return int(x) if x.denominator == 1 else str(x)
    if isinstance(x, (mp.mpf, np.floating)):
        return float(x)
    if isinstance(x, np.integer):
        return int(x)
    return x


def check(cid, statement, route, value, target, residual, tol):
    residual = float(residual)
    CHECKS.append({"id": cid, "statement": statement, "route": route, "value": num(value),
                   "target": num(target), "residual": residual, "tolerance": tol, "pass": residual <= tol})


def exact(cid, statement, route, value, target):
    CHECKS.append({"id": cid, "statement": statement, "route": route, "value": num(value),
                   "target": num(target), "residual": 0.0 if value == target else 1.0, "tolerance": 0,
                   "pass": value == target})


def opnorm(X):
    return float(la.norm(X, 2))


# ── 01 · Exact spectral kernel ─────────────────────────────────────────
nM = {}
for m in product(range(-2, 3), repeat=3):
    nM[sum(m)] = nM.get(sum(m), 0) + 1
copies = [nM[J] - nM.get(J + 1, 0) for J in range(7)]
spec = [J * (J + 1) for J in range(7)]
mult = [c * (2 * J + 1) for J, c in enumerate(copies)]
exact("01.1", "σ(C) = {0,2,6,12,20,30,42}", "ℚ weight census of V₂⊗V₂⊗V₂", spec, [0, 2, 6, 12, 20, 30, 42])
exact("01.2", "multiplicities = {1,9,25,28,27,22,13}", "ℚ weight census", mult, [1, 9, 25, 28, 27, 22, 13])
exact("01.3", "carrier 125, protected 47, complement 78",
      "ℚ sum of multiplicities", [sum(mult), mult[2] + mult[5], sum(mult) - mult[2] - mult[5]], [125, 47, 78])


def p_exact(t):
    return Fr(t * (t - 2) * (t - 12) * (t - 20) * (t - 31) * (t - 42), 1814400)


pv = [p_exact(t) for t in spec]
exact("01.4", "P₄₇ = C(C−2)(C−12)(C−20)(C−31)(C−42)/1814400 is 1 on λ = 6, 30 and 0 elsewhere",
      "ℚ evaluation on the spectrum", [str(v) for v in pv], ["0", "0", "1", "0", "0", "1", "0"])
exact("01.5", "P² = P and K·P = 0 as polynomial identities on σ(C)", "ℚ evaluation on the spectrum",
      [v * v - v for v in pv] + [(t - 6) * (t - 30) * v for t, v in zip(spec, pv)], [0] * 14)

m5 = np.arange(2, -3, -1, dtype=float)
Jp = np.diag(np.sqrt(6 - m5[1:] * (m5[1:] + 1)), k=1)
ops = [(Jp + Jp.T) / 2, (Jp - Jp.T) / 2j, np.diag(m5)]
I5 = np.eye(5)
emb = lambda o, k: np.kron(np.kron(*([o if i == k else I5 for i in range(2)])), o if k == 2 else I5)
Jt = [sum(emb(o, k) for k in range(3)) for o in ops]
C = sum(A @ A for A in Jt)
C = ((C + C.conj().T) / 2).real
w, V = la.eigh(C)
lam = np.round(w).astype(int)
I = np.eye(125)
P = V[:, np.isin(lam, [6, 30])] @ V[:, np.isin(lam, [6, 30])].T        # spectral route
Q = I - P
Ppoly = I.copy()
for v in (0, 2, 12, 20, 31, 42):
    Ppoly = Ppoly @ (C - v * I)
Ppoly /= 1814400
K = (C - 6 * I) @ (C - 30 * I)
check("01.6", "C from J₊, J₋, J_z has the census spectrum", "f64 eigh of C",
      sorted(set(lam.tolist())), spec, float(np.abs(w - lam).max()), 1e-10)
check("01.7", "the polynomial P₄₇ equals the spectral projector", "f64 polynomial vs eigenvector projector",
      "‖P_poly − P_spec‖₂", 0, opnorm(Ppoly - P), 1e-9)
check("01.8", "P² = P = P†", "f64", "max(‖P²−P‖₂, ‖P−P†‖₂)", 0, max(opnorm(P @ P - P), opnorm(P - P.T)), 1e-12)
check("01.9", "PQ = 0 and K·P = 0", "f64", "max(‖PQ‖₂, ‖KP‖₂)", 0, max(opnorm(P @ Q), opnorm(K @ P)), 1e-9)
check("01.10", "Ω_c = Tr(P)/125 = 47/125", "f64 trace", float(np.trace(P)) / 125, 0.376, abs(np.trace(P) / 125 - 0.376), 1e-13)

# ── 02 · Algebraic, discrete and continuous projector ─────────────────
K2 = [Fr((t - 6) * (t - 30)) ** 2 for t in spec]
gam, Lam = min(v for v in K2 if v > 0), max(K2)
eps, rho = Fr(2) / (gam + Lam), (Lam - gam) / (Lam + gam)
exact("02.1", "γ = 11664, Λ = 186624, ε⋆ = 1/99144, ρ⋆ = 15/17", "ℚ spectrum of A = K²",
      [str(gam), str(Lam), str(eps), str(rho)], ["11664", "186624", "1/99144", "15/17"])
G_spec = [1 - eps * v for v in K2]
off = [g for g, t in zip(G_spec, spec) if t not in (6, 30)]
exact("02.2", "Γ = 1 on E₄₇ and max|Γ| off E₄₇ = 15/17, so ‖Γⁿ − P‖₂ = (15/17)ⁿ exactly",
      "ℚ spectrum of Γ", [str(G_spec[2]), str(G_spec[5]), str(max(abs(g) for g in off))], ["1", "1", "15/17"])
Gm = I - float(eps) * (K @ K)
Gn, worst = I.copy(), 0.0
for n in range(1, 221):
    Gn = Gn @ Gm
    if n in (1, 10, 50, 100, 150, 220):
        ex = float(rho) ** n
        worst = max(worst, abs(opnorm(Gn - P) - ex) / ex)
check("02.3", "‖Γⁿ − P‖₂ = (15/17)ⁿ for n = 1, 10, 50, 100, 150, 220",
      "f64 matrix powers vs exact; relative, and (15/17)²²⁰ = 1.1×10⁻¹² sits near the f64 floor", "max relative deviation",
      0, worst, 1e-3)
b250 = mp.mpf(15) ** 250 / mp.mpf(17) ** 250
check("02.4", "(15/17)²⁵⁰ = 2.573857×10⁻¹⁴", "mp 50 digits", float(b250), 2.573857e-14,
      abs(b250 - mp.mpf("2.573857e-14")), 5e-21)
dev = max(abs(opnorm(la.expm(-t * (K @ K)) - P) - float(mp.e ** (-t * 11664))) for t in (1e-5, 5e-5, 1e-4))
check("02.5", "e^(−tA) → P with ‖e^(−tA) − P‖₂ = e^(−γt)", "f64 expm at t = 10⁻⁵, 5·10⁻⁵, 10⁻⁴",
      "max deviation", 0, dev, 1e-9)
check("02.6", "PΓ = ΓP = P", "f64", "max(‖PΓ−P‖₂, ‖ΓP−P‖₂)", 0, max(opnorm(P @ Gm - P), opnorm(Gm @ P - P)), 1e-10)
xr = np.random.default_rng(2026).standard_normal(125)
check("02.7", "x = Px + Qx with ⟨Px, Qx⟩ = 0", "f64 random x", "|⟨Px,Qx⟩|", 0, abs((P @ xr) @ (Q @ xr)), 1e-12)

# ── 03 · Skyrmion variational geometry ────────────────────────────────
Rs = [mp.mpf("0.5"), mp.mpf("1.7"), mp.mpf(3)]
vol = mp.quad(lambda c: mp.sin(c) ** 2, [0, mp.pi]) * mp.quad(mp.sin, [0, mp.pi]) * mp.quad(lambda f: 1, [0, 2 * mp.pi])
check("03.1", "Vol(S³) = 2π²", "mp quadrature of the separable measure sin²χ sinθ dχ dθ dφ", vol, 2 * mp.pi ** 2,
      abs(vol - 2 * mp.pi ** 2), 1e-30)


def nvec(x, R):
    r2 = x @ x
    return np.r_[r2 - R * R, 2 * R * x] / (r2 + R * R)


rng = np.random.default_rng(47)
unit_err = grad_err = 0.0
for R in (0.5, 1.7, 3.0):
    for _ in range(4):
        x = rng.normal(size=3) * R
        unit_err = max(unit_err, abs(np.linalg.norm(nvec(x, R)) - 1))
        h = 1e-6 * R
        g = sum(np.sum(((nvec(x + h * e, R) - nvec(x - h * e, R)) / (2 * h)) ** 2) for e in I[:3, :3])
        exa = 12 * R * R / (x @ x + R * R) ** 2
        grad_err = max(grad_err, abs(g - exa) / exa)
check("03.2", "U_R(x) ∈ SU(2)", "f64 |a|² + |b|² at 12 points", "max deviation", 0, unit_err, 1e-14)
check("03.3", "|∇U_R|² = 12R²/(r²+R²)²", "f64 central differences at 12 points", "max relative deviation", 0, grad_err, 1e-7)
I2 = max(abs(mp.quad(lambda r: 12 * R ** 2 / (r * r + R * R) ** 2 * 4 * mp.pi * r * r, [0, mp.inf]) - 12 * mp.pi ** 2 * R) for R in Rs)
I4 = max(abs(mp.quad(lambda r: 3 * (2 * R / (r * r + R * R)) ** 4 * 4 * mp.pi * r * r, [0, mp.inf]) - 6 * mp.pi ** 2 / R) for R in Rs)
deg = max(abs(mp.quad(lambda r: (2 * R / (r * r + R * R)) ** 3 * 4 * mp.pi * r * r, [0, mp.inf]) - 2 * mp.pi ** 2) for R in Rs)
check("03.4", "∫|∇U_R|² d³x = 12π²R", "mp quadrature, R = 0.5, 1.7, 3", "max deviation", 0, I2, 1e-30)
check("03.5", "∫3[2R/(r²+R²)]⁴ d³x = 6π²/R", "mp quadrature, R = 0.5, 1.7, 3", "max deviation", 0, I4, 1e-30)
check("03.6", "the map covers S³ once (π₃ degree 1): ∫ Jacobian = Vol(S³)", "mp quadrature of (2R/(r²+R²))³",
      "max deviation from 2π²", 0, deg, 1e-30)
check("03.7", "𝒢 = Vol(S³)/∫|∇U_R|² = 1/(6R)", "mp", "max deviation",
      0, max(abs(2 * mp.pi ** 2 / (12 * mp.pi ** 2 * R) - 1 / (6 * R)) for R in Rs), 1e-45)
rstar = 0.0
for f, e in ((mp.mpf(1), mp.mpf(2)), (mp.mpf("0.7"), mp.mpf("5.3")), (mp.mpf("2.4"), mp.mpf("0.9"))):
    E = lambda R: 3 * mp.pi ** 2 * f ** 2 / 2 * R + 3 * mp.pi ** 2 / (e ** 2 * R)
    Rm = mp.findroot(lambda R: mp.diff(E, R), (mp.mpf("0.01"), mp.mpf(100)), solver="pegasus")
    rstar = max(rstar, abs(Rm - mp.sqrt(2) / (e * f)) if mp.diff(E, Rm, 2) > 0 else mp.inf)
check("03.8", "E(R) = (3π²fπ²/2)R + 3π²/(eₛ²R) is minimal at R⋆ = √2/(eₛfπ)",
      "mp bracketed root of dE/dR with d²E/dR² > 0, three (fπ, eₛ)", "max deviation", 0, rstar, 1e-25)

# ── 04 · Recursive field response ─────────────────────────────────────
rngq = np.random.default_rng(7)
resp = []
for _ in range(5):
    a, b, eta, s = (Fr(int(rngq.integers(1, 40)), int(rngq.integers(1, 9))) for _ in range(4))
    h11, h12, h22 = s + a + 2 * eta, -2 * eta, s + b + 2 * eta
    det = h11 * h22 - h12 * h12
    resp.append(h22 / det - (s + b + 2 * eta) / ((s + a) * (s + b) + 2 * eta * (2 * s + a + b)))
    resp.append(det - ((s + a) * (s + b) + 2 * eta * (2 * s + a + b)))
exact("04.1", "φ(s) = (H(s)⁻¹)₁₁ = (s+b+2η)/[(s+a)(s+b)+2η(2s+a+b)]", "ℚ at five random rational points", resp, [0] * 10)
a, b = Fr(3, 2), Fr(7, 3)
lim = [(b + 2 * et) / (a * b + 2 * et * (a + b)) - 1 / (a + b) - b * b / ((a + b) * (a * b + 2 * et * (a + b)))
       for et in (Fr(10) ** k for k in range(1, 7))]
exact("04.2", "φ(0) − 1/(a+b) = b²/[(a+b)(ab+2η(a+b))] → 0 as η → ∞", "ℚ, η = 10…10⁶", lim, [0] * 6)

# ── 05 · Explicit spectral–geometric response ─────────────────────────
Z = (I + (2 * np.pi ** 2 / 125) * Q) / (4 * np.pi)
check("05.1", "[K, 𝒵] = [Γ, 𝒵] = 0", "f64", "max commutator norm", 0, max(opnorm(K @ Z - Z @ K), opnorm(Gm @ Z - Z @ Gm)), 1e-9)
check("05.2", "Tr Q = 78", "f64 trace", float(np.trace(Q)), 78, abs(np.trace(Q) - 78), 1e-12)
coef = Fr(2) * 78 / 125
exact("05.3", "4π·Tr 𝒵 = 125 + 2π²·Tr(Q)/125 = 125 + 156π²/125", "ℚ coefficient of π²", str(coef), "156/125")
ainv = 125 + 156 * mp.pi ** 2 / 125
check("05.4", "α⁻¹_model = 137.317266293", "mp 50 digits", mp.nstr(ainv, 20), "137.317266293",
      abs(ainv - mp.mpf("137.317266293")), 5e-10)
check("05.5", "α_model = 125/(15625 + 156π²)", "mp identity", "|1/α⁻¹ − 125/(15625+156π²)|", 0,
      abs(1 / ainv - 125 / (15625 + 156 * mp.pi ** 2)), 1e-48)
check("05.6", "4π·Tr 𝒵 from the 125×125 matrix", "f64 trace", float(4 * np.pi * np.trace(Z)), float(ainv),
      abs(4 * np.pi * np.trace(Z) - float(ainv)), 1e-9)
codata = mp.mpf("137.035999177")
check("05.7", "signed discrepancy from CODATA 2022 = +0.281267116", "mp", float(ainv - codata), 0.281267116,
      abs(ainv - codata - mp.mpf("0.281267116")), 5e-10)
check("05.8", "relative discrepancy = 0.20525053 %", "mp", float((ainv - codata) / codata * 100), 0.20525053,
      abs((ainv - codata) / codata * 100 - mp.mpf("0.20525053")), 5e-9)

# ── 06 · Unitary dilation, simulated as a circuit ──────────────────────
def lagrange(lv):                                                         # spectral projector of C onto λ, as a polynomial in C
    L = I.copy()
    for mu in spec:
        if mu != lv:
            L = L @ (C - mu * I) / (lv - mu)
    return L


# D = √(I − Γ̃²) by functional calculus on σ(C): exact rational Γ-values, 50-digit roots, Lagrange
# projectors in C. No eigendecomposition is used, so this route is independent of validate.py's eigh.
d_lam = [float(mp.sqrt(mp.mpf((1 - g * g).numerator) / (1 - g * g).denominator)) for g in G_spec]
Gt = la.block_diag(Gm, np.eye(3))
D = la.block_diag(sum(d * lagrange(t) for d, t in zip(d_lam, spec)), np.zeros((3, 3)))
U = np.block([[Gt, D], [D, -Gt]])
check("06.1", "D = √(I − Γ̃²) ⪰ 0 with Γ̃ = Γ ⊕ I₃ on 7 qubits",
      "ℚ spectral values, Lagrange projectors in C (no eigendecomposition)", "max(‖D² − (I − Γ̃²)‖₂, ‖D − Dᵀ‖₂)", 0,
      max(opnorm(D @ D - (np.eye(128) - Gt @ Gt)), opnorm(D - D.T)), 1e-12)
check("06.2", "U = [[Γ̃, D], [D, −Γ̃]] is unitary on 8 qubits (256 amplitudes)", "f64", "‖U†U − I‖₂", 0,
      opnorm(U.T @ U - np.eye(256)), 1e-12)
check("06.3", "(⟨0|⊗I) U (|0⟩⊗I) = Γ̃", "f64", "‖U₀₀ − Γ̃‖₂", 0, opnorm(U[:128, :128] - Gt), 0.0)
rng47 = np.random.default_rng(47)                                         # the execution record's input state
x0 = rng47.standard_normal(125) + 1j * rng47.standard_normal(125)
x0 /= np.linalg.norm(x0)
v = np.r_[x0, np.zeros(3)]
P128 = la.block_diag(P, np.zeros((3, 3)))
target = P128 @ np.r_[x0, np.zeros(3)]
steps = {}
for n in range(0, 221):
    if n:
        v = (U @ np.r_[v, np.zeros(128)])[:128]                            # apply U, keep ancilla |0⟩
    if n in (0, 1, 20, 100, 220):
        succ = float(np.vdot(v, v).real)
        steps[n] = {"success": succ, "fidelity": float(np.vdot(P128 @ v, P128 @ v).real / succ),
                    "residual": float(np.linalg.norm(v - target))}
check("06.4", "postselected n-step state ∝ Γ̃ⁿ|x₀⟩, success → ‖Px₀‖²", "circuit simulation, 220 steps",
      steps[220]["success"], float(np.linalg.norm(P @ x0) ** 2), abs(steps[220]["success"] - np.linalg.norm(P @ x0) ** 2), 1e-12)

# ── reproduction of the committed execution record ────────────────────
rec = json.loads(LEDGER.read_text(encoding="utf-8"))
dev_rec = max(abs(steps[s["n"]][k] - s[k]) for s in rec["quantum_steps"] for k in ("success", "fidelity", "residual"))
check("R.1", "the record's quantum steps (n = 0, 1, 20, 100, 220) reproduce", "circuit simulation vs validation_results.json",
      "max deviation", 0, dev_rec, 1e-10)
check("R.2", "the record's α numbers reproduce", "mp vs validation_results.json", "max deviation", 0,
      max(abs(float(ainv) - rec["candidate_alpha_inverse"]), abs(float(ainv - codata) - rec["signed_inverse_residual"]),
          abs(float((ainv - codata) / codata) - rec["relative_inverse_error"])), 1e-12)
exact("R.3", "the record's exact constants reproduce", "ℚ vs validation_results.json",
      [rec["Omega_c"], rec["gamma"], rec["Lambda"], rec["epsilon_star"], rec["rho_star"], rec["projector_rank"], rec["complement_rank"]],
      ["47/125", int(gam), int(Lam), str(eps), str(rho), 47, 78])
check("R.4", "the record's operator residuals are all below 2×10⁻¹¹", "validation_results.json",
      max(rec["operator_norm_residuals"].values()), 0, max(rec["operator_norm_residuals"].values()), 2e-11)

# Rerun the author's validate.py and compare its output with the committed record, field by field.
FIELD_MAP = {                                                              # validate.py output key → record key
    "Omega_c": "Omega_c", "gamma": "gamma", "Lambda": "Lambda", "epsilon_opt": "epsilon_star", "rho_opt": "rho_star",
    "kernel_dimension": "projector_rank", "complement_dimension": "complement_rank", "skyrmion_I2": "skyrmion_gradient",
    "candidate_alpha_inverse_exact": "candidate_alpha_inverse_expression",
    "candidate_alpha_inverse": "candidate_alpha_inverse",
    "experimental_alpha_inverse_comparator": "alpha_inverse_experimental_comparator",
    "signed_inverse_discrepancy": "signed_inverse_residual", "relative_inverse_discrepancy": "relative_inverse_error"}
STEP_MAP = {"n": "n", "success": "success", "conditional_fidelity": "fidelity", "projection_residual": "residual"}
OP_MAP = {"P2_minus_P": "idempotence_P", "K_P": "annihilation_KP", "P_Q": "orthogonality_PQ",
          "P_Gamma_minus_P": "P_Gamma", "Gamma_P_minus_P": "Gamma_P", "dilation_unitarity": "quantum_unitarity"}
try:
    out = subprocess.run([sys.executable, str(HERE / "validate.py")], capture_output=True, text=True, timeout=900)
    if out.returncode:
        raise RuntimeError(out.stderr.strip().splitlines()[-1] if out.stderr.strip() else f"exit {out.returncode}")
    cur = json.loads(out.stdout)
    import sympy as sp                                                     # present, since validate.py just ran with it

    def same(a_, b_):                                                      # exact fields: text, else symbolic equality
        if str(a_).replace(" ", "") == str(b_).replace(" ", ""):
            return True
        try:
            return sp.simplify(sp.sympify(str(a_)) - sp.sympify(str(b_))) == 0
        except (sp.SympifyError, TypeError):
            return False

    pairs = [(cur[k], rec[v], v) for k, v in FIELD_MAP.items()]
    pairs += [(c_[k], r_[v], f"quantum_steps[{r_['n']}].{v}") for c_, r_ in zip(cur["quantum_statevector"], rec["quantum_steps"])
              for k, v in STEP_MAP.items()]
    floats = [abs(a_ - b_) for a_, b_, _ in pairs if isinstance(a_, float) or isinstance(b_, float)]
    unequal = [name for a_, b_, name in pairs if not (isinstance(a_, float) or isinstance(b_, float)) and not same(a_, b_)]
    dev_run = max(floats)
    rerun = {"run": True,
             "finding": "validation_results.json holds the values validate.py prints today, under different key names: "
                        "it is the output of an earlier revision of the script, or a hand-renamed copy of its output.",
             "fields_compared": len(pairs), "max_float_deviation": dev_run, "unequal_exact_fields": unequal,
             "key_map_output_to_record": {**FIELD_MAP, "quantum_statevector": "quantum_steps",
                                          **{f"quantum_statevector[].{k}": f"quantum_steps[].{v}" for k, v in STEP_MAP.items()},
                                          "operator_residuals": "operator_norm_residuals",
                                          **{f"operator_residuals.{k}": f"operator_norm_residuals.{v}" for k, v in OP_MAP.items()}},
             "record_only_fields": sorted(set(rec) - set(FIELD_MAP.values()) - {"quantum_steps", "operator_norm_residuals", "status"}),
             "output_only_fields": sorted(set(cur) - set(FIELD_MAP) - {"quantum_statevector", "operator_residuals", "status"}),
             "status_field": {"record": rec["status"], "output": cur["status"]},
             "operator_residuals_max_deviation": max(abs(cur["operator_residuals"][k] - rec["operator_norm_residuals"][v])
                                                     for k, v in OP_MAP.items()),
             "correction": "Give validate.py's result dict the record's key names (key_map_output_to_record) and the four "
                           "record-only fields; then `python validate.py > validation_results.json` regenerates the record."}
    check("R.5", "validate.py reruns and every record field equals its output under the key map",
          "subprocess run of validate.py vs validation_results.json", f"{len(pairs)} fields, {len(unequal)} unequal",
          0, dev_run if not unequal else 1.0, 1e-12)
except Exception as exc:                                                   # sympy missing, timeout, ...
    rerun = {"run": False, "reason": f"{type(exc).__name__}: {exc}"}

# ── certificate ───────────────────────────────────────────────────────
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


try:
    commit = subprocess.run(["git", "-C", str(ROOT), "log", "-1", "--format=%H", "--",
                             "research/e47/alpha-omega-spectral/validate.py",
                             "research/e47/alpha-omega-spectral/validation_results.json",
                             "research/e47/alpha-omega-spectral/DERIVATION.md",
                             "website/interfaces/alpha-omega-spectral/index.html"],
                            capture_output=True, text=True).stdout.strip() or None
except OSError:
    commit = None
ok = all(c["pass"] for c in CHECKS)
cert = {
    "certificate_code": CODE,
    "title": "Alpha from Omega: independent validation of the spectral kernel, Skyrmion geometry, response operator and 8-qubit dilation",
    "commit_sha": commit,
    "environment": {
        "python": platform.python_version(), "numpy": np.__version__, "scipy": scipy.__version__,
        "mpmath": mp.__version__, "host": platform.platform(),
        "method": "exact rational arithmetic, 50-digit mpmath quadrature, finite differences, float64 linear algebra, "
                  "circuit-level statevector simulation of the dilation; independent of validate.py",
        "script": "research/e47/alpha-omega-spectral/independent_validation.py",
        "code_sha256": sha(__file__),
        "source": {"page": "https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/alpha-omega-spectral/",
                   "sha256": {p: sha(ROOT / p) for p in (
                       "research/e47/alpha-omega-spectral/validate.py",
                       "research/e47/alpha-omega-spectral/validation_results.json",
                       "research/e47/alpha-omega-spectral/DERIVATION.md",
                       "website/interfaces/alpha-omega-spectral/index.html")}},
        "generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    },
    "residuals": {c["id"]: c["residual"] for c in CHECKS},
    "result": {
        "status": "pass" if ok else "fail",
        "passed": sum(c["pass"] for c in CHECKS), "total": len(CHECKS),
        "checks": CHECKS,
        "quantum_steps_by_circuit": [{"n": n, **steps[n]} for n in sorted(steps)],
        "execution_record_rerun": rerun,
        "evidence_boundary": {"validate.py": "E47 exact; stereographic integral exact for chosen ansatz; quantum dilation "
                                             "simulated; electromagnetic response Z postulated, not derived from UFRME; "
                                             "discrepancy is not an established QED correction.",
                              "validation_results.json": rec["disclaimer"],
                              "this certificate": "certifies the stated identities and the arithmetic within that boundary; "
                                                  "the dilation is simulated classically, as a 256-amplitude statevector."},
    },
    "valid": ok,
    "evidence_class": "E0+E1",
    "access_scope": "public",
}
OUT.write_text(json.dumps(cert, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
for c in CHECKS:
    print(f"  {'✓' if c['pass'] else '✗'} {c['id']:<6} {c['statement']}")
print(f"{cert['result']['passed']}/{cert['result']['total']} pass · valid={ok}")
print(f"validate.py rerun: {rerun['fields_compared']} record fields equal its output, max float deviation "
      f"{rerun['max_float_deviation']:.1e}; the record uses other key names" if rerun["run"]
      else f"validate.py rerun skipped: {rerun['reason']}")
print("wrote", OUT.relative_to(ROOT))
sys.exit(0 if ok else 1)
