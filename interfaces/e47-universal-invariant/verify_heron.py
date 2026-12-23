"""E47 Heron–Newton exact rational spectral recovery and unitary covariance audit."""
import json
import numpy as np
from fractions import Fraction

CASIMIR=(0,2,6,12,20,30,42)
MULTIPLICITIES=(1,3,5,4,3,2,1)
SPECTRUM=[((lam-6)*(lam-30))**2 for lam in CASIMIR]
assert sorted(set(SPECTRUM))==[0,11664,12544,19600,32400,186624]
assert sum((2*j+1)*m for j,m in enumerate(MULTIPLICITIES))==125
assert sum((2*j+1)*m for j,m in enumerate(MULTIPLICITIES) if SPECTRUM[j]==0)==47
c=Fraction(11664,2)
rho=Fraction(15,17)

def heron_error(n):
    eigenvalues=[1-Fraction(mu,1)/c for mu in SPECTRUM]
    for _ in range(n):
        eigenvalues=[(v+1/v)/2 for v in eigenvalues]
    projector_eigs=[int(mu==0) for mu in SPECTRUM]
    return max(abs(float((1+v)/2-p)) for v,p in zip(eigenvalues,projector_eigs))

def exact_error(n):
    a=Fraction(15,16)**(2**n)
    return float(a/(1-a))

history=[]
for n in range(11):
    err=heron_error(n)
    closed=exact_error(n)
    assert abs(err-closed)<2e-14
    history.append(dict(step=n,max_projector_error=err,closed_form_error=closed))
h_step=next(n for n in range(30) if heron_error(n)<1e-13)
r_step=next(n for n in range(500) if float(rho**n)<1e-13)
assert (h_step,r_step)==(9,240)

rng=np.random.default_rng(47)
z=rng.normal(size=(125,125))+1j*rng.normal(size=(125,125))
W,_=np.linalg.qr(z)
A=np.diag(np.concatenate([np.repeat(SPECTRUM[j],(2*j+1)*m) for j,m in enumerate(MULTIPLICITIES)]))
Ac=W@A@W.conj().T
cov_err=float(np.linalg.norm(Ac@W-W@A,ord="fro"))
assert cov_err<1e-7
P=np.diag((np.diag(A)==0).astype(float))
PW=W@P@W.conj().T
assert np.linalg.norm(PW@PW-PW,ord=2)<1e-12
result=dict(casimir_spectrum=SPECTRUM,protected_rank=47,carrier_dimension=125,c=int(c),
            gamma_optimal="15/17",**{"heron_steps_below_1e-13":h_step,
            "richardson_steps_below_1e-13":r_step},
            max_heron_conjugation_residual_fro=cov_err,heron_history=history,
            matrix_inverse_cost_included=False,quantum_circuit_executed=False,
            random_unitary_test="linear algebra conjugation check",
            interpretive_analogies=["Einstein covariance only","Bohm not a dynamical identification"])
with open("heron_audit.json","w",encoding="utf-8") as f: json.dump(result,f,indent=2)
print(json.dumps(result,indent=2))
