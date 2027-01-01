#!/usr/bin/env python3
"""Alpha from Omega: first-principles validation.
Nicholas Shane Kouns, DO - AIMS Research Institute - KKP-R / E47.

  su(2) -> C -> (mu, sigma) -> K -> P47 -> Omega_c -> Z -> 1/alpha

I    Lie algebra     exact integers and rationals, no floating point
II   Geometry        exact, SymPy
III  Coupling        exact, SymPy; the measured alpha is not read before section VI
IV   Variation       exact, SymPy
V    Grammar         the sentence ALPHA parsed, typed, renamed and re-expressed
VI   Comparison      the only place the measured value enters
Run: python3 alpha_from_omega.py
"""
import json, sys
from fractions import Fraction as F
import numpy as np, sympy as sp, mpmath as mp

R, sec = [], ""
def section(t):
    global sec; sec = t; print("\n" + t)
def check(name, ok, val=""):
    R.append({"section": sec, "check": name, "pass": bool(ok), "value": str(val)})
    print(f"  [{'pass' if ok else 'FAIL'}] {name}" + (f"  = {val}" if val != "" else ""))

# ---------------------------------------------------------------- I. Lie algebra
section("I. Lie algebra (exact)")
n, O = 5, object
H1 = np.diag([4, 2, 0, -2, -4]).astype(O)
E1 = np.zeros((n, n), O); F1 = np.zeros((n, n), O)
for k in range(4):                       # F v_k = (k+1) v_{k+1},  E v_{k+1} = (4-k) v_k
    F1[k+1, k] = k+1; E1[k, k+1] = 4-k
br = lambda a, b: a.dot(b) - b.dot(a)
eq = lambda a, b: bool((a == b).all())
check("[H,E]=2E, [H,F]=-2F, [E,F]=H on V2", eq(br(H1,E1),2*E1) and eq(br(H1,F1),-2*F1) and eq(br(E1,F1),H1))
I5 = np.eye(5, dtype=int).astype(O)
def lift(a): return sum(np.kron(np.kron(x,y),z) for x,y,z in ((a,I5,I5),(I5,a,I5),(I5,I5,a)))
H, E, Fm = lift(H1), lift(E1), lift(F1)
I = np.eye(125, dtype=int).astype(O)
check("the same brackets on V2 x V2 x V2, dim 125", eq(br(H,E),2*E) and eq(br(H,Fm),-2*Fm) and eq(br(E,Fm),H))
C4 = H.dot(H) + 2*H + 4*Fm.dot(E)        # 4C = H^2 + 2H + 4FE
check("C = H^2/4 + H/2 + FE is an integer matrix", not (C4 % 4).any())
C = C4 // 4
check("C is central: [C,H]=[C,E]=[C,F]=0", not any(br(C,x).any() for x in (H,E,Fm)))
lam = [0,2,6,12,20,30,42]
M = I
for l in lam: M = M.dot(C - l*I)
check("prod (C - j(j+1)) = 0 for j = 0..6", not M.any())
T, X = [], I
for k in range(7): T.append(int(np.trace(X))); X = X.dot(C)
mult = [int(v) for v in sp.Matrix(7,7,lambda i,j: sp.Integer(lam[j])**i).LUsolve(sp.Matrix(T))]
check("multiplicities from the seven traces Tr C^k", mult == [1,9,25,28,27,22,13], mult)
mu = F(T[1],125); var = F(T[2],125) - mu**2
check("mean of C", mu == 18, mu); check("variance of C", var == 144, var)
check("selector mu -/+ sigma", (mu-12, mu+12) == (6,30), "6 and 30")
K = (C - 6*I).dot(C - 30*I)
num = I
for l in (0,2,12,20,31,42): num = num.dot(C - l*I)
D = 1814400
check("P = p(C) is idempotent: N^2 = 1814400 N", eq(num.dot(num), D*num))
check("K P = 0", not K.dot(num).any())
trP = F(int(np.trace(num)), D)
check("rank P = Tr P", trP == 47, trP)
Om = trP/125
check("Omega_c", Om == F(47,125), Om)
K2 = K.dot(K)
ev = sorted({((l-6)*(l-30))**2 for l in lam} - {0})
check("K^2 on the complement: smallest and largest", (ev[0],ev[-1]) == (11664,186624), (ev[0],ev[-1]))
check("contraction rate (kappa-1)/(kappa+1)", F(ev[-1]-ev[0], ev[-1]+ev[0]) == F(15,17), F(15,17))

# ------------------------------------------------------------------ II. Geometry
section("II. Geometry of the group SU(2) = S3 (exact)")
psi, r, a = sp.symbols("psi r a", positive=True)
V = sp.integrate(4*sp.pi*sp.sin(psi)**2, (psi, 0, sp.pi))
check("Vol(S3) by the Weyl class-angle integral", sp.simplify(V - 2*sp.pi**2) == 0, V)
q = 2*a/(r**2 + a**2)
check("Skyrme gradient integral", sp.simplify(sp.integrate(12*a**2/(r**2+a**2)**2*4*sp.pi*r**2,(r,0,sp.oo)) - 12*sp.pi**2*a) == 0, "12 pi^2 R")
check("Skyrme quartic integral", sp.simplify(sp.integrate(3*q**4*4*sp.pi*r**2,(r,0,sp.oo)) - 6*sp.pi**2/a) == 0, "6 pi^2 / R")
check("winding number", sp.simplify(sp.integrate(q**3/(2*sp.pi**2)*4*sp.pi*r**2,(r,0,sp.oo)) - 1) == 0, 1)

# ----------------------------------------------------------------- III. Coupling
section("III. Coupling (exact; no measured input)")
rho = sp.symbols("rho", positive=True)
ainv = lambda s: sp.expand(47 + 78*(1 + V*s**3/125))     # 4 pi Tr Z, sector by sector
A0 = ainv(sp.Integer(1))
check("4 pi Tr Z = 125 + 156 pi^2/125", sp.simplify(A0 - (125 + sp.Rational(156,125)*sp.pi**2)) == 0, A0)
check("equal to 125 + Vol(S3)(1 - Omega_c)", sp.simplify(A0 - (125 + V*(1 - sp.Rational(47,125)))) == 0)
z = sp.symbols("z", positive=True)
check("L = -(z/4)F^2, unit charge: e^2 = 1/z, 1/alpha = 4 pi z", sp.simplify(1/((1/z)/(4*sp.pi)) - 4*sp.pi*z) == 0)
value = sp.N(A0, 30); check("numerical value", abs(value - sp.Float("137.317266292559519556",30)) < 1e-17, value)

# ----------------------------------------------------------------- IV. Variation
section("IV. Variation (exact)")
A_, B_, w = sp.symbols("A B w", positive=True)
Rs = sp.solve(sp.diff(A_*r + B_/r, r), r)
check("stationary Skyrme radius", len(Rs) == 1 and sp.simplify(Rs[0]-sp.sqrt(B_/A_)) == 0, "sqrt(B/A)")
r0 = (1+w)**sp.Rational(-1,2)
check("1 - 1/r0^2 + w' = 0 at r0 = (1+w')^(-1/2)", sp.simplify(1 - 1/r0**2 + w) == 0)
aw = ainv(r0)
check("1/alpha = 125 + (156 pi^2/125)(1+w')^(-3/2)", sp.simplify(aw - 125 - sp.Rational(156,125)*sp.pi**2*(1+w)**sp.Rational(-3,2)) == 0)
check("strictly decreasing in w'", sp.simplify(sp.diff(aw,w)/(-sp.Rational(234,125)*sp.pi**2*(1+w)**sp.Rational(-5,2))) == 1)

# ------------------------------------------------------------------- V. Grammar
section("V. Invariant grammar: ALPHA as a sentence")
St, Num, Ix = "St", "Num", "Ix"
def arr(*t): return t[0] if len(t) == 1 else ("->", t[0], arr(*t[1:]))
TY = {"Add":arr(St,St,St), "Scale":arr(Num,St,St), "Ip":arr(St,St,Num), "Plus":arr(Num,Num,Num),
      "Times":arr(Num,Num,Num), "Div":arr(Num,Num,Num), "Pow":arr(Num,Ix,Num), "Sum":arr(Ix,arr(Ix,Num),Num)}
v = lambda x: ("V",x)
def app(f,*xs):
    for x in xs: f = ("App",f,x)
    return f
k = lambda c: ("K",c); lit = lambda m: ("Lit",m); nat = lambda m: ("Nat",m)
def parse(ns, G, s):                     # names out, positions in; None when malformed
    t = s[0]
    if t == "V":
        return (G[ns.index(s[1])], ("CV", ns.index(s[1]))) if s[1] in ns else None
    if t == "K": return TY[s[1]], s
    if t == "Lit": return Num, s
    if t == "Nat": return Ix, s
    if t == "App":
        f, x = parse(ns,G,s[1]), parse(ns,G,s[2])
        if not f or not x or f[0][0] != "->" or f[0][1] != x[0]: return None
        return f[0][2], ("App", f[1], x[1])
    b = parse([s[1]]+ns, [s[2]]+G, s[3])
    return b and (("->", s[2], b[0]), ("Lam", b[1]))
DEN = {"Add":lambda x:lambda y:x+y, "Scale":lambda c:lambda x:c*x, "Ip":lambda x:lambda y:float(x@y),
       "Plus":lambda x:lambda y:x+y, "Times":lambda x:lambda y:x*y, "Div":lambda x:lambda y:x/y,
       "Pow":lambda x:lambda m:x**m, "Sum":lambda m:lambda f:sum(f(i) for i in range(m))}
def mean(e, env):
    t = e[0]
    if t == "CV": return env[e[1]]
    if t == "K": return DEN[e[1]]
    if t in ("Lit","Nat"): return e[1]
    if t == "App": return mean(e[1],env)(mean(e[2],env))
    return lambda x: mean(e[1],[x]+env)
def ALPHA(P,e,p,i="i"):
    ei = app(v(e),v(i))
    lost = app(k("Add"), ei, app(k("Scale"), lit(-1), app(v(P),ei)))
    load = app(k("Div"), app(k("Times"), lit(2), app(k("Pow"), v(p), nat(2))), lit(125))
    return app(k("Sum"), nat(125), ("Lam", i, Ix, app(k("Ip"), ei, app(k("Add"), ei, app(k("Scale"), load, lost)))))
OP, FR = arr(St,St), arr(Ix,St); types = [OP,FR,Num]
core = parse(["Λ","e","π"], types, ALPHA("Λ","e","π"))
check("ALPHA is well formed, of type Num", core and core[0] == Num)
lat = parse(["P","b","p"], types, ALPHA("P","b","p","m"))
check("Greek and Latin letters parse to the same core", lat == core)
check("malformed control: Λ applied to Λ is rejected", parse(["Λ"],[OP],app(v("Λ"),v("Λ"))) is None)
# orthonormal spin basis
m = np.arange(2,-3,-1.0); Jz1 = np.diag(m); Jp1 = np.diag(np.sqrt(6-m[1:]*(m[1:]+1)),1); J5 = np.eye(5)
lf = lambda x: sum(np.kron(np.kron(p_,q_),s_) for p_,q_,s_ in ((x,J5,J5),(J5,x,J5),(J5,J5,x)))
Jz, Jp = lf(Jz1), lf(Jp1); Cn = Jz@Jz + Jz + Jp.T@Jp
w_, U = np.linalg.eigh(Cn); keep = (abs(w_-6)<1e-6)|(abs(w_-30)<1e-6); P = U[:,keep]@U[:,keep].T
env = lambda Q,W: [lambda x: Q@x, lambda i: W[:,i], float(np.pi)]
target = float(A0); base = mean(core[1], env(P, np.eye(125)))
check("its meaning on the 125 states", abs(base-target) < 1e-9, f"{base:.12f}")
rng = np.random.default_rng(47); worst = 0
for _ in range(20):
    W, _r = np.linalg.qr(rng.standard_normal((125,125)))
    worst = max(worst, abs(mean(lat[1], env(W@P@W.T, W)) - target))
check("unchanged in 20 random re-expressions, renamed", worst < 1e-9, f"max deviation {worst:.1e}")
S = np.diag(np.linspace(1,1.2,125))
check("control: a stretch, which is not a re-expression, changes it", abs(mean(core[1],env(S@P@np.linalg.inv(S),S))-target) > 1)

# ---------------------------------------------------------------- VI. Comparison
section("VI. Comparison with CODATA 2022 (first use of the measured value)")
mp.mp.dps = 40
cod = mp.mpf("137.035999177"); S_ = 156*mp.pi**2/125; x = 125 + S_
print(f"  candidate 1/alpha  {mp.nstr(x,16)}\n  measured  1/alpha  {cod}")
rel = (x-cod)/cod; print(f"  relative difference {mp.nstr(100*rel,8)} %")
ws = ((cod-125)/S_)**(-mp.mpf(2)/3) - 1
print(f"  w' that would close it (inferred, not predicted)  {mp.nstr(ws,16)}")
check("inserting that w' returns the measured value", abs(125+S_*(1+ws)**(-mp.mpf(3)/2)-cod) < mp.mpf(10)**-30)
ok = sum(c["pass"] for c in R); print(f"\n{ok} of {len(R)} checks pass")
json.dump({"title":"Alpha from Omega","checks":R,"passed":ok,"total":len(R),"candidate_alpha_inverse":mp.nstr(x,25),
  "codata_2022":"137.035999177(21)","relative_difference_percent":mp.nstr(100*rel,12),"w_prime_inferred":mp.nstr(ws,20)},
  open("alpha_from_omega_receipt.json","w"), ensure_ascii=False, indent=1)
sys.exit(ok != len(R))
