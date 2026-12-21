#!/usr/bin/env python3
"""E47 spectral identity transport: exact carrier + independent numerical realization."""
import itertools
import json
import math
import platform
from collections import Counter
from fractions import Fraction
import numpy as np
import sympy as sp

# First principles: count weights of three copies of spin 2.
weights = Counter(sum(m) for m in itertools.product(range(-2, 3), repeat=3))
mult = [weights[j] - weights[j+1] for j in range(7)]
spectrum = [j*(j+1) for j in range(7)]
dims = [(2*j+1)*mult[j] for j in range(7)]
assert mult == [1,3,5,4,3,2,1] and dims == [1,9,25,28,27,22,13]
D = 1814400
n = 125
k = 47
x = sp.Symbol("x")
N = x*(x-2)*(x-12)*(x-20)*(x-31)*(x-42)
K = (x-6)*(x-30)
chi = sp.prod(x-z for z in spectrum)
p = N/D
assert sp.rem(sp.expand(p*p-p), chi, x) == 0
assert sp.rem(sp.expand(K*p), chi, x) == 0
assert sum(int(p.subs(x,c))*d for c,d in zip(spectrum,dims)) == k
ratios = [abs(1-Fraction(((c-6)*(c-30))**2,99144)) for c in spectrum if c not in (6,30)]
assert max(ratios) == Fraction(15,17)

# Exact rational spin-2 representation in a non-orthonormal weight basis.
# The adjoint here is weighted by the Gram metric diag(1/binomial(4,i)).
I = sp.eye(5)
jp = sp.zeros(5)
jm = sp.zeros(5)
for i,m in enumerate(range(-2,3)):
    if i<4: jp[i+1,i] = 2-m
    if i>0: jm[i-1,i] = 2+m
jz = sp.diag(-2,-1,0,1,2)
def tot(a):
    return sp.kronecker_product(a,I,I)+sp.kronecker_product(I,a,I)+sp.kronecker_product(I,I,a)
Z, U, L = map(tot,(jz,jp,jm))
C = Z*Z + (U*L+L*U)/2
I125 = sp.eye(n)
G5 = sp.diag(*[sp.Rational(1,math.comb(4,i)) for i in range(5)])
G = sp.kronecker_product(G5,G5,G5)
assert C.T*G == G*C
poly = I125
for c in (0,2,12,20,31,42):
    poly = poly*(C-c*I125)
P = poly/D
Kmat = (C-6*I125)*(C-30*I125)
assert P*P == P and P.T*G == G*P
assert Kmat*P == sp.zeros(n) and sp.trace(P) == k
# Verify full finite spectrum multiplicities using polynomial spectral projectors.
for c,d in zip(spectrum,dims):
    q = I125
    for t in spectrum:
        if t != c: q=q*(C-t*I125)/(c-t)
    assert q*q == q and sp.trace(q) == d
# Exact transfer of a nontrivial mixed logical state between two distinct padded bases.
# Rational permutation embeddings are exact; they represent abstract E47 coordinates.
A = sp.zeros(125,k)
B = sp.zeros(64,k)
for i in range(k):
    A[(7*i+3)%125,i]=1
    B[(5*i+1)%64,i]=1
u = sp.Matrix(range(1,k+1))
v = sp.Matrix([(-1)**i for i in range(k)])
r = (u*u.T)/(3*(u.dot(u))) + (2*v*v.T)/(3*(v.dot(v)))
T = B*A.T
ra,rb = A*r*A.T,B*r*B.T
assert A.T*A == sp.eye(k) and B.T*B == sp.eye(k)
assert T.T*T == A*A.T and T*T.T == B*B.T
assert T*ra*T.T == rb and B.T*rb*B == r and sp.trace(rb)==1
Q = sp.diag(*[sp.Rational(i,k-1) for i in range(k)])
assert sp.trace(A*Q*A.T*ra) == sp.trace(B*Q*B.T*rb) == sp.trace(Q*r)

# Numerically reconstruct the orthonormal physical Casimir independently.
I=np.eye(5)
jp=np.zeros((5,5),complex)
for i,m in enumerate(range(-2,2)): jp[i+1,i]=np.sqrt(6-m*(m+1))
jm=jp.conj().T
def total(a): return np.kron(np.kron(a,I),I)+np.kron(np.kron(I,a),I)+np.kron(np.kron(I,I),a)
c=sum(total(a)@total(a) for a in ((jp+jm)/2,(jp-jm)/(2j),np.diag(np.arange(-2,3))))
w,ev=np.linalg.eigh(c)
V=ev[:,np.isclose(w,6)|np.isclose(w,30)]
assert V.shape == (125,k)
# Independent 64-dimensional complex isometry, nontrivial gauge/basis.
rng=np.random.default_rng(47)
W=np.linalg.qr(rng.normal(size=(64,k))+1j*rng.normal(size=(64,k)))[0]
z=rng.normal(size=(k,k))+1j*rng.normal(size=(k,k))
rho=z@z.conj().T; rho/=np.trace(rho)
T=W@V.conj().T
ra=V@rho@V.conj().T; rb=T@ra@T.conj().T
effect=np.diag(np.linspace(0,1,k))
ea=V@effect@V.conj().T; eb=W@effect@W.conj().T
proj=V@V.conj().T
gamma=np.eye(125)-((c-6*np.eye(125))@(c-30*np.eye(125)))@((c-6*np.eye(125))@(c-30*np.eye(125)))/99144
res={
 "numerical_isometry_A":float(np.linalg.norm(V.conj().T@V-np.eye(k),2)),
 "numerical_isometry_B":float(np.linalg.norm(W.conj().T@W-np.eye(k),2)),
 "numerical_projector_idempotence":float(np.linalg.norm(proj@proj-proj,2)),
 "numerical_source_partial_inverse":float(np.linalg.norm(T.conj().T@T-proj,2)),
 "numerical_destination_partial_inverse":float(np.linalg.norm(T@T.conj().T-W@W.conj().T,2)),
 "numerical_logical_recovery":float(np.linalg.norm(W.conj().T@rb@W-rho,2)),
 "numerical_trace_error":float(abs(np.trace(rb)-1)),
 "numerical_born_probability_error":float(abs(np.trace(ea@ra)-np.trace(eb@rb))),
 "numerical_contraction_ratio":float(np.linalg.norm(gamma-proj,2)),
}
assert all(v<1e-12 for name,v in res.items() if name!="numerical_contraction_ratio")
assert abs(res["numerical_contraction_ratio"]-15/17)<1e-12
# Fixed state, changing measurement context.
u,v=V[:,0],V[:,1]
fixed=np.outer(u,u.conj())
h=np.sqrt(.1)*u+np.sqrt(.9)*v
a=np.sqrt(.9)*u+np.sqrt(.1)*v
Eh,Ea=np.outer(h,h.conj()),np.outer(a,a.conj())
curve=[]
for lam in (0,.25,.5,.75,1):
    E=(1-lam)*Eh+lam*Ea
    assert min(np.linalg.eigvalsh(E))>=-1e-12
    assert min(np.linalg.eigvalsh(np.eye(125)-E))>=-1e-12
    prob=float(np.trace(E@fixed).real)
    assert abs(prob-(.1+.8*lam))<1e-12
    curve.append([lam,prob])
result={
 "python":platform.python_version(),"numpy":np.__version__,"sympy":sp.__version__,
 "carrier_dimension":125,"logical_dimension":47,"complement_dimension":78,
 "spin_multiplicities":mult,"sector_dimensions":dims,"exact_contraction_ratio":"15/17",
 "exact_checks":{"casimir_weighted_adjoint":True,"all_seven_spectral_projectors":True,
 "actual_carrier_projector_idempotence":True,"actual_carrier_kernel":True,
 "rank":True,"symbolic_quotient_identities":True,"rational_transport":True,
 "rational_partial_inverses":True,"rational_logical_recovery":True,"rational_born_invariance":True},
 "numerical_residuals":res,"fixed_state_measurement_curve":curve,
 "scope":"finite-dimensional encoded states; no biological or physical hardware claim"
}
print(json.dumps(result,indent=2))
