#!/usr/bin/env python3
"""E47 universal invariant: exact Casimir certificate and classical 8-qubit dilation simulation.
Requires numpy and sympy. Does not simulate physical quantum hardware or gate synthesis.
"""
import json
import math
import numpy as np
import sympy as sp

mult=(1,3,5,4,3,2,1)
spins=tuple(range(7))
casimirs=tuple(j*(j+1) for j in spins)
dims=tuple((2*j+1)*m for j,m in zip(spins,mult))
kvals=tuple((c-6)*(c-30) for c in casimirs)
mu=tuple(k*k for k in kvals)
assert sum(dims)==125 and sum(d for j,d in enumerate(dims) if j in (2,5))==47
positive=sorted(set(mu)-{0})
gamma,L=positive[0],positive[-1]
epsilon=sp.Rational(2,gamma+L)
rho=sp.Rational(L-gamma,L+gamma)
assert epsilon==sp.Rational(1,99144) and rho==sp.Rational(15,17)
assert [sp.simplify(1-epsilon*mu[j]) for j in range(7)]==[sp.Rational(103,153),sp.Rational(10825,12393),1,sp.Rational(15,17),sp.Rational(9943,12393),1,-sp.Rational(15,17)]
x=sp.Symbol('x')
poly=sp.prod(1-x/sp.Integer(v) for v in positive)
assert sp.simplify(poly.subs(x,0))==1 and all(sp.simplify(poly.subs(x,v))==0 for v in positive)
assert sp.simplify(sp.Rational(5,16)/sp.pi**2*2*sp.pi**2/125)==sp.Rational(1,200)
assert sp.Rational(78,200)==sp.Rational(39,100)
assert sp.Rational(78,125)*(sp.Rational(1,2)+sp.Rational(1,8))==sp.Rational(39,100)

# Three explicit spin-2 angular momentum representations; tensor Casimir.
j=2
ms=np.array([2,1,0,-1,-2],dtype=float)
Jp=np.zeros((5,5),dtype=complex)
for col,m in enumerate(ms):
    if col>0: Jp[col-1,col]=math.sqrt((j-m)*(j+m+1))
Jm=Jp.conj().T
jx=(Jp+Jm)/2
jy=(Jp-Jm)/(2.0j)
jz=np.diag(ms)
I5=np.eye(5,dtype=complex)
def lift(M):
    return (np.kron(np.kron(M,I5),I5)+np.kron(np.kron(I5,M),I5)+np.kron(np.kron(I5,I5),M))
Jx,Jy,Jz=map(lift,(jx,jy,jz))
C=Jx@Jx+Jy@Jy+Jz@Jz
C=(C+C.conj().T)*.5
lam,V=np.linalg.eigh(C)
assert np.max(np.abs(np.sort(lam)-np.sort(np.repeat(casimirs,dims))))<1e-10
k=(lam-6)*(lam-30)
a=k*k
mask=np.isclose(a,0,atol=1e-10)
assert int(mask.sum())==47
P=(V[:,mask]@V[:,mask].conj().T)
Q=np.eye(125)-P
Gamma=(V*(1-float(epsilon)*a))@V.conj().T
Pi_err=float(np.linalg.norm(P@P-P,2))
Gamma_p_err=float(np.linalg.norm(Gamma@P-P,2))
assert Pi_err<1e-12 and Gamma_p_err<1e-12
# Functional calculus, polynomial evaluated on exact spectral data, reconstructed.
poly_values=np.array([float(poly.subs(x,int(round(u)))) for u in a])
poly_proj=(V*poly_values)@V.conj().T
poly_err=float(np.linalg.norm(poly_proj-P,2))
assert poly_err<1e-12

# Embedding C^125 into 7 qubits, +1 ancilla qubit -> C^256.
S=np.zeros((128,128),dtype=complex)
S[:125,:125]=Gamma
sv,SV=np.linalg.eigh((S+S.conj().T)/2)
defects=1-sv**2
assert np.min(defects)>-2e-12
defects[np.abs(defects)<5e-12]=0
D=(SV*np.sqrt(np.maximum(0,defects)))@SV.conj().T
U=np.block([[S,D],[D,-S]])
Uerr=float(np.linalg.norm(U.conj().T@U-np.eye(256),2))
assert Uerr<1e-11
Ppad=np.zeros((128,128),dtype=complex)
Ppad[:125,:125]=P
Dp=np.eye(128)-Ppad
Up=np.block([[Ppad,Dp],[Dp,-Ppad]])
Uperr=float(np.linalg.norm(Up.conj().T@Up-np.eye(256),2))
assert Uperr<1e-11

rng=np.random.default_rng(47)
psi=rng.normal(size=125)+1j*rng.normal(size=125)
psi/=np.linalg.norm(psi)
state=np.r_[psi,np.zeros(3,dtype=complex)]
trajectory_err=0.0
for n in range(1,221):
    # State-vector evolution by U, then projection of ancilla onto |0>.
    evolved=U@np.r_[state,np.zeros(128,dtype=complex)]
    state=evolved[:128]
    trajectory_err=max(trajectory_err,float(np.linalg.norm(state[:125]-(V*((1-float(epsilon)*a)**n))@(V.conj().T@psi))))
post=float(np.vdot(state,state).real)
occupancy=float(np.linalg.norm(P@psi)**2)
err_bound=float(rho**(2*220))
assert 0<=post-occupancy<1e-10
assert trajectory_err<1e-10
harmonic=float(sp.Rational(78,125)*sp.log(2))
result={
 'carrier_dim':125,'rank_P':47,'rank_Q':78,'casimir_multiplicities':dict(zip(map(str,casimirs),dims)),
 'sigma_K':sorted(set(kvals)),'sigma_A_positive':positive,'epsilon_star':str(epsilon), 'rho_star':str(rho),
 'projector_idempotence_error':Pi_err,'gamma_projector_error':Gamma_p_err,'polynomial_projector_error':poly_err,
 'unitarity_error_256':Uerr,'projector_unitarity_error_256':Uperr,
 'rounds':220,'trajectory_max_error':trajectory_err,'seed':47,
 'kernel_occupancy':occupancy,'postselection_220':post,'postselection_gap':post-occupancy,
 'theoretical_error_norm_220':float(rho**220),'probability_tail_bound_220':err_bound,
 'trace_H':'39/100','harmonic_normalized_limit':harmonic,
 'simulation':'NumPy complex state vector / sequential ancilla-zero extraction; no quantum hardware'
}
print(json.dumps(result,indent=2,sort_keys=True))
