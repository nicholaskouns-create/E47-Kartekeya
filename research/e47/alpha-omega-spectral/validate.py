#!/usr/bin/env python3
"""KKP alpha-omega spectral boundary: exact algebra and constructive non-identifiability.
Requires: sympy. No experimental electromagnetic constants are imported or fitted.
"""
import math
import sympy as s
t=s.symbols("t")
spectrum=[(0,1),(2,9),(6,25),(12,28),(20,27),(30,22),(42,13)]
p=s.prod(t-j for j in [0,2,12,20,31,42])/s.Integer(1814400)
m=s.prod(t-j for j,_ in spectrum)
assert s.rem(p*p-p,m,t)==0
assert s.rem((t-6)*(t-30)*p,m,t)==0
assert sum(mult*int(p.subs(t,v)) for v,mult in spectrum)==47
assert sum(mult for _,mult in spectrum)==125
assert sum(mult for v,mult in spectrum if v in (6,30))==47
a,b,eta=s.symbols("a b eta",positive=True)
H=s.Matrix([[a+2*eta,-2*eta],[-2*eta,b+2*eta]])
phi=s.factor((H.inv()*s.Matrix([1,0]))[0])
assert s.simplify(phi-(b+2*eta)/(a*b+2*eta*(a+b)))==0
assert s.limit(phi,eta,s.oo)==1/(a+b)
r=s.symbols("r",nonnegative=True)
assert s.simplify(s.integrate(48*s.pi*r*r/(r*r+1)**2,(r,0,s.oo))-12*s.pi**2)==0
assert s.simplify(s.integrate(3*(2/(r*r+1))**4*4*s.pi*r*r,(r,0,s.oo))-6*s.pi**2)==0
def candidate_alpha_inverse(a0,b0,es=1.0,fpi=1.0,M0=1.0):
    B=(a0+b0)/(M0*es*fpi)
    return math.sqrt(2)*math.pi/(3*B)
v1=candidate_alpha_inverse(1,1)
v2=candidate_alpha_inverse(2,2)
assert abs(v1-2*v2)<1e-14
print("PASS E47 exact projector rank 47/125")
print("PASS scalar susceptibility and strong-locking limit")
print("PASS Skyrmion ansatz gradient integrals")
print("PASS independent countermodels:",v1,v2)
print("CONCLUSION: Omega_c alone does not uniquely fix the gauge coupling in the stated UFRME")
