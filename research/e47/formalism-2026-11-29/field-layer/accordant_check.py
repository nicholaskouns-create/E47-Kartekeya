"""Field layer, parts (a)–(b): relativistic parent and closure feedback (SymPy, exact)."""
import sympy as sp
res = []
def ok(name, cond):
    res.append((name, bool(cond))); print(("PASS " if cond else "FAIL ") + name, flush=True)

t, x, y, z = sp.symbols('t x y z', real=True)
hbar, m, c, beta, K0 = sp.symbols('hbar m c beta Lambda_K', positive=True)

# (a) relativistic parent: complex scalar in polar form, 1/c limit -> corrected Galilean Lagrangian
rho = sp.Function('rho', positive=True)(t, x); s = sp.Function('s')(t, x)
S = -m*c**2*t + s
L_KG = (1/(2*m*c**2))*(hbar**2*sp.diff(rho, t)**2/(4*rho) + rho*sp.diff(S, t)**2) \
       - (1/(2*m))*(hbar**2*sp.diff(rho, x)**2/(4*rho) + rho*sp.diff(S, x)**2) - m*c**2*rho/2
L_KG = sp.expand(L_KG)
L_gal = -rho*sp.diff(s, t) - rho*sp.diff(s, x)**2/(2*m) - hbar**2*sp.diff(rho, x)**2/(8*m*rho)
remainder = sp.simplify(L_KG - L_gal)
ok("KG polar form = corrected Galilean L + O(1/c^2) (rest energy cancels)", sp.simplify(sp.limit(remainder, c, sp.oo)) == 0 and sp.simplify(remainder*c**2).has(c) is False)

# (b) closure feedback, flat 1D, m = hbar = 1
r = sp.Function('r', positive=True)(t, x); Sg = sp.Function('S')(t, x)
psi = sp.Function('psi')(t, x); lam = sp.Function('lam')(t, x); f = sp.Function('f')(t, x)
U = sp.Function('U')
L = (-r*sp.diff(Sg, t) - r*sp.diff(Sg, x)**2/2 - U(r) - sp.diff(r, x)**2/(8*r)
     - beta*(K0 - psi)**2 + lam*(psi - f - sp.diff(r*sp.diff(Sg, x), x)))
E = {v: sp.euler_equations(L, [v], [t, x])[0].lhs for v in (psi, lam, Sg, r)}
ok("delta/delta psi: lambda = -2 beta (Lambda_K - psi)", sp.simplify(sp.solve(E[psi], lam)[0] + 2*beta*(K0 - psi)) == 0)
lam_sol = -2*beta*(K0 - psi)
cont = sp.diff(r, t) + sp.diff(r*sp.diff(Sg - 2*beta*psi, x), x)
ES = sp.simplify(E[Sg].subs(lam, lam_sol).doit())
ok("delta/delta S: d_t rho + div(rho grad(S - 2 beta psi)) = 0", sp.simplify(ES - cont) == 0 or sp.simplify(ES + cont) == 0)
# closure field obeys (1 - 2 beta div rho grad) psi = f - d_t rho, on shell
psi_def = f + sp.diff(r*sp.diff(Sg, x), x)                       # delta/delta lambda
rho_t_onshell = -sp.diff(r*sp.diff(Sg - 2*beta*psi, x), x)
lhs = psi - 2*beta*sp.diff(r*sp.diff(psi, x), x); rhs = f - rho_t_onshell
ok("(1 - 2 beta div rho grad) psi_C = f - d_t rho, given psi_C = f + div(rho grad S)", sp.simplify((lhs - rhs).subs(psi, psi_def) - (psi_def - psi).subs(psi, psi_def)) == 0 or sp.simplify(sp.expand((lhs - rhs)).subs(psi, psi_def)) == 0)
# phase-shifted Schrodinger form: S = St + 2 beta psi gives NLS with extra potential V_C
St = sp.Function('St')(t, x)
Er = sp.simplify(E[r].subs(lam, lam_sol).doit())
Qb = -sp.Rational(1, 2)*sp.diff(sp.sqrt(r), x, 2)/sp.sqrt(r)
VC = 2*beta*sp.diff(psi, t) - 2*beta**2*sp.diff(psi, x)**2
HJ = sp.diff(St, t) + sp.diff(St, x)**2/2 + sp.diff(U(r), r) + Qb + VC
ok("delta/delta rho, with S = St + 2 beta psi: quantum HJ for St with V_C = 2 beta d_t psi - 2 beta^2 |grad psi|^2",
   sp.simplify(Er.subs(Sg, St + 2*beta*psi).doit() + HJ) == 0 or sp.simplify(Er.subs(Sg, St + 2*beta*psi).doit() - HJ) == 0)

# Parts (c)–(f) — Skyrme witness, curvature, weak field, RG — run fast in accordant_check2.py
print(sum(c for _, c in res), "/", len(res))
