#!/usr/bin/env python3
"""Exact symbolic E47 finite projector / pseudoinverse replay; no quantum hardware."""
import sympy as s
x=s.Symbol("lambda")
D=s.Integer(1814400)
spectrum=[0,2,6,12,20,30,42]
multiplicity=[1,9,25,28,27,22,13]
K=(x-6)*(x-30)
Q=x*(x-2)*(x-12)*(x-20)*(x-42)
N=s.expand(Q*(x-31))
R=-x**4+71*x**3-1352*x**2+5488*x+10080
M=s.prod(x-v for v in spectrum)
def rem(poly): return s.rem(s.cancel(poly),M,x).expand()
assert s.expand(D-N-K*R)==0
assert s.simplify(s.invert(Q,K)-(x-31)/D)==0
P=N/D; G=R/D; Kplus=s.expand(G*(1-P))
checks={
 "bezout":rem(P+K*G-1),
 "idempotence":rem(P*P-P),
 "kernel":rem(K*P),
 "inverse_complement":rem(K*Kplus-(1-P)),
 "penrose_1":rem(K*Kplus*K-K),
 "penrose_2":rem(Kplus*K*Kplus-Kplus),
 "preserves_kernel":rem(Kplus*P),
 "reflection":rem((2*P-1)**2-1),
}
assert all(v==0 for v in checks.values()),checks
eigenvalues=[P.subs(x,v) for v in spectrum]
assert eigenvalues==[0,0,1,0,0,1,0]
assert sum(m*p for m,p in zip(multiplicity,eigenvalues))==47
assert sum(multiplicity)==125
print("Exact quotient:",R)
print("Projector spectrum:",eigenvalues)
print("Projector rank: 47/125")
for name in checks: print("PASS",name)
print("All exact symbolic checks passed")
