#!/usr/bin/env python3
"""The self-energy constant of the E47 Skyrmion, derived step by step.

kappa = 5/(16 pi^2) is the Coulomb self-energy coefficient of the baryon density of
the unit-degree Skyrmion U_R (the inverse stereographic map of section 03):
U = kappa Q^2/R, or U = c Q^2/(4 pi R) with c = 4 pi kappa = 5/(4 pi).

Every step is an exact SymPy identity, asserted. The value is then confirmed by
two independent quadratures at 30 digits: the field-energy integral and the
potential-energy integral. The same formula recovers the textbook c = 3/5 for a
uniformly charged ball, which fixes the convention.

Run:  python self_energy_constant.py   (requires sympy and mpmath)
"""
import sympy as sp
import mpmath as mpm

r, R, s, t = sp.symbols("r R s t", positive=True)
phi = sp.symbols("phi", positive=True)       # 0 < phi < pi/2 throughout
pi = sp.pi
steps = []

def check(label, expr, target=0):
    ok = sp.simplify(expr - target) == 0
    assert ok, label
    steps.append(label)
    print(f"  [exact] {label}")

print("Self-energy constant of the E47 Skyrmion\n")

print("1. Hedgehog: U_R = cos f + i sin f (r.sigma),  f(r) = 2 arctan(R/r)")
f = 2 * sp.atan(R / r)
check("cos f = (r^2 - R^2)/(r^2 + R^2)", sp.expand_trig(sp.cos(f)), (r**2 - R**2) / (r**2 + R**2))
check("sin f = 2Rr/(r^2 + R^2)", sp.expand_trig(sp.sin(f)), 2 * R * r / (r**2 + R**2))
check("f(0+) = pi and f(oo) = 0", sp.limit(f, r, 0, "+") - pi + sp.limit(f, r, sp.oo))

print("\n2. Baryon density: B0 = -sin^2 f f' / (2 pi^2 r^2)")
B0 = -sp.sin(f)**2 * sp.diff(f, r) / (2 * pi**2 * r**2)
check("B0 = 4R^3 / (pi^2 (r^2 + R^2)^3) = (1/2pi^2)(2R/(r^2 + R^2))^3", B0, 4 * R**3 / (pi**2 * (r**2 + R**2)**3))
B0 = 4 * R**3 / (pi**2 * (r**2 + R**2)**3)
check("4 pi Int_0^oo r^2 B0 dr = 1", sp.integrate(4 * pi * r**2 * B0, (r, 0, sp.oo)), 1)

print("\n3. Enclosed charge: Q(r) = 4 pi Int_0^r s^2 B0(s) ds")
Q = (2 / pi) * (sp.atan(r / R) + R * r * (r**2 - R**2) / (r**2 + R**2)**2)
check("Q'(r) = 4 pi r^2 B0", sp.diff(Q, r), 4 * pi * r**2 * B0)
check("Q(0+) = 0", sp.limit(Q, r, 0, "+"))
check("Q(oo) = 1", sp.limit(Q, r, sp.oo), 1)

print("\n4. Field energy (Heaviside-Lorentz, kernel 1/(4 pi |x - y|)): E = Q/(4 pi r^2)")
print("   U = (1/2) Int E^2 d^3x = Int_0^oo Q^2/(8 pi r^2) dr;  with r = R t, U = kappa/R")
Q1 = Q.subs(R, 1).subs(r, t)
check("Q(R t) with radius R equals Q(t) with radius 1", Q.subs(r, R * t), Q1)
check("dr/r^2 = (1/R) dt/t^2, so U = (1/R) Int_0^oo Q(t)^2/(8 pi t^2) dt",
      sp.diff(R * t, t) / (R * t)**2, 1 / (R * t**2))

print("\n5. Substitution t = tan(phi), i.e. f = pi - 2 phi (half the polar angle on S^3)")
g = phi - sp.sin(4 * phi) / 4
check("Q(tan phi) = (2/pi) g(phi),  g = phi - sin(4 phi)/4",
      sp.expand_trig(Q1.subs(t, sp.tan(phi)) - (2 / pi) * g).subs(sp.atan(sp.tan(phi)), phi))
check("dt/t^2 = dphi / sin^2(phi)", sp.diff(sp.tan(phi), phi) / sp.tan(phi)**2, 1 / sp.sin(phi)**2)
print("   so kappa = (1/(8 pi)) (4/pi^2) J = J/(2 pi^3),  J = Int_0^(pi/2) g^2/sin^2(phi) dphi")

print("\n6. Integration by parts with g' = 1 - cos 4phi = 2 sin^2(2 phi)")
gp = sp.diff(g, phi)
check("g' = 2 sin^2(2 phi)", gp, 2 * sp.sin(2 * phi)**2)
check("g = (8/3) phi^3 + O(phi^5) near 0", sp.series(g, phi, 0, 5).removeO(), sp.Rational(8, 3) * phi**3)
check("boundary term g^2 cot(phi) -> 0 at phi = 0", sp.limit(g**2 * sp.cot(phi), phi, 0, "+"))
check("boundary term g^2 cot(phi) = 0 at phi = pi/2", (g**2 * sp.cot(phi)).subs(phi, pi / 2))
check("2 g g' cot(phi) = 16 g sin(phi) cos^3(phi)", sp.expand_trig(2 * g * gp * sp.cot(phi) - 16 * g * sp.sin(phi) * sp.cos(phi)**3))

print("\n7. The two integrals")
I1 = sp.integrate(phi * sp.sin(phi) * sp.cos(phi)**3, (phi, 0, pi / 2))
I2 = sp.integrate(sp.sin(4 * phi) * sp.sin(phi) * sp.cos(phi)**3, (phi, 0, pi / 2))
check("I1 = Int_0^(pi/2) phi sin(phi) cos^3(phi) dphi = 3 pi/64", I1, 3 * pi / 64)
check("I2 = Int_0^(pi/2) sin(4 phi) sin(phi) cos^3(phi) dphi = pi/32", I2, pi / 32)
J = 16 * I1 - 4 * I2
check("J = 16 I1 - 4 I2 = 3 pi/4 - pi/8 = 5 pi/8", J, 5 * pi / 8)

print("\n8. The constant")
kappa = sp.simplify(J / (2 * pi**3))
check("kappa = (5 pi/8)/(2 pi^3) = 5/(16 pi^2)", kappa, 5 / (16 * pi**2))
U_direct = sp.integrate(sp.simplify(Q**2 / (8 * pi * r**2)), (r, 0, sp.oo))
check("U(R) = Int_0^oo Q^2/(8 pi r^2) dr = 5/(16 pi^2 R), by direct integration", U_direct, 5 / (16 * pi**2 * R))
c = 4 * pi * kappa
check("shape factor c = 4 pi kappa = 5/(4 pi)", c, 5 / (4 * pi))

print("\n9. Convention check: a uniformly charged ball, by the same formula")
Qball_in, Qball_out = r**3, sp.Integer(1)
U_ball = sp.integrate(Qball_in**2 / (8 * pi * r**2), (r, 0, 1)) + sp.integrate(Qball_out**2 / (8 * pi * r**2), (r, 1, sp.oo))
check("uniform ball of radius 1: c = 4 pi U = 3/5", 4 * pi * U_ball, sp.Rational(3, 5))

print("\n10. With the E47 coupling")
check("(2 pi^2/125) kappa = 1/200  (one complement state)", 2 * pi**2 / 125 * kappa, sp.Rational(1, 200))
check("(156 pi^2/125) kappa = 39/100  (all 78 complement states)", 156 * pi**2 / 125 * kappa, sp.Rational(39, 100))
check("massless scalar exchange, L = -g psi B0: W(R) = -g^2 kappa/R = -5 g^2/(16 pi^2 R)",
      -sp.Symbol("g")**2 * kappa / R, -5 * sp.Symbol("g")**2 / (16 * pi**2 * R))

print("\n11. Independent quadratures at 30 digits (R = 1)")
mpm.mp.dps = 30
k_exact = 5 / (16 * mpm.pi**2)
Qn = lambda x: (2 / mpm.pi) * (mpm.atan(x) + x * (x * x - 1) / (x * x + 1)**2)
Bn = lambda x: 4 / (mpm.pi**2 * (x * x + 1)**3)
k_field = mpm.quad(lambda x: Qn(x)**2 / (8 * mpm.pi * x * x), [0, 1, mpm.inf])
# Potential of a spherical charge: Phi(r) = Q(r)/(4 pi r) + Int_r^oo B0(s) s ds; U = (1/2) Int B0 Phi d^3x.
Phi = lambda x: Qn(x) / (4 * mpm.pi * x) + mpm.quad(lambda y: Bn(y) * y, [x, mpm.inf])
k_potential = mpm.quad(lambda x: 0.5 * Bn(x) * Phi(x) * 4 * mpm.pi * x * x, [0, 1, mpm.inf])
J_num = mpm.quad(lambda p: (p - mpm.sin(4 * p) / 4)**2 / mpm.sin(p)**2, [0, mpm.pi / 2])
for label, val, ref in (("field-energy quadrature", k_field, k_exact),
                        ("potential-energy quadrature", k_potential, k_exact),
                        ("J by quadrature vs 5 pi/8", J_num, 5 * mpm.pi / 8)):
    assert abs(val - ref) < mpm.mpf(10)**-20, label
    print(f"  [30 dp]  {label}: {mpm.nstr(val, 25)}")
print(f"  exact    5/(16 pi^2) = {mpm.nstr(k_exact, 25)}")
print(f"  exact    5/(4 pi)    = {mpm.nstr(5 / (4 * mpm.pi), 25)}")

print(f"\nAll {len(steps)} exact identities hold; both quadratures agree with 5/(16 pi^2) beyond 20 digits.")
