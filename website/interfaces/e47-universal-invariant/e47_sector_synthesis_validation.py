#!/usr/bin/env python3
"""E47 seven-sector controlled-rotation / projector-dilation numerical certificate.
No Qiskit transpilation or hardware execution is claimed.
"""
import json
from fractions import Fraction
import numpy as np
j=2.0
ms=np.array([2.,1.,0.,-1.,-2.])
raising=np.zeros((5,5),dtype=np.complex128)
for col,m in enumerate(ms):
    if col: raising[col-1,col]=np.sqrt((j-m)*(j+m+1))
Jx=(raising+raising.conj().T)/2
Jy=(raising-raising.conj().T)/(2j)
Jz=np.diag(ms)
i5=np.eye(5,dtype=np.complex128)
def total(g):
    return np.kron(np.kron(g,i5),i5)+np.kron(np.kron(i5,g),i5)+np.kron(np.kron(i5,i5),g)
J=[total(a) for a in (Jx,Jy,Jz)]
C=sum((a@a for a in J),np.zeros((125,125),dtype=np.complex128))
C=(C+C.conj().T)/2
v,V=np.linalg.eigh(C)
spins=range(7)
cs=[k*(k+1) for k in spins]
mult=[1,3,5,4,3,2,1]
expected_dims=[(2*k+1)*m for k,m in zip(spins,mult)]
projectors=[]
for c,d in zip(cs,expected_dims):
    mask=np.isclose(v,c,atol=1e-9,rtol=0)
    assert int(mask.sum())==d
    projectors.append(V[:,mask]@V[:,mask].conj().T)
P=sum((projectors[k] for k in (2,5)),np.zeros((125,125),dtype=complex))
assert np.linalg.norm(P@P-P,2)<1e-12
lam=[Fraction(1,1)-Fraction(((c-6)*(c-30))**2,99144) for c in cs]
assert lam==[Fraction(103,153),Fraction(10825,12393),Fraction(1),Fraction(15,17),Fraction(9943,12393),Fraction(1),-Fraction(15,17)]
Gamma=sum((float(x)*e for x,e in zip(lam,projectors)),np.zeros((125,125),dtype=complex))
assert np.linalg.norm(Gamma@P-P,2)<1e-12
# Seven-qubit carrier and one ancilla; ancilla-first block ordering.
i128=np.eye(128,dtype=complex)
P128=np.zeros((128,128),dtype=complex);P128[:125,:125]=P
G128=np.zeros((128,128),dtype=complex);G128[:125,:125]=Gamma
pad=i128.copy();pad[:125,:125]=0
sector128=[]
for e in projectors:
    q=np.zeros((128,128),dtype=complex);q[:125,:125]=e
    sector128.append(q)
Z=np.array([[1,0],[0,-1]],dtype=complex)
X=np.array([[0,1],[1,0]],dtype=complex)
R=np.zeros((256,256),dtype=complex)
rotations=[]
for idx,(x,e) in enumerate(zip(lam,sector128)):
    angle=2*np.arccos(float(x))
    # R_y(angle) Z = cos(angle/2)Z + sin(angle/2)X.
    R+=np.kron(np.cos(angle/2)*Z+np.sin(angle/2)*X,e)
    rotations.append({'spin_j':idx,'casimir':cs[idx],'dimension':expected_dims[idx],
                      'gamma_eigenvalue':str(x),'ry_angle_rad':float(angle)})
R+=np.kron(X,pad) # Padded λ = 0; defect = 1.
D=sum((np.sqrt(max(0,1-float(x)**2))*e for x,e in zip(lam,sector128)),np.zeros((128,128),dtype=complex))+pad
U=np.block([[G128,D],[D,-G128]])
Uperp=np.kron(Z,P128)+np.kron(X,i128-P128)
error_structured=float(np.linalg.norm(U-R,2))
error_unitarity=float(np.linalg.norm(U.conj().T@U-np.eye(256),2))
error_projector_unitarity=float(np.linalg.norm(Uperp.conj().T@Uperp-np.eye(256),2))
error_exact_block=float(np.linalg.norm(Uperp[:128,:128]-P128,2))
assert error_structured<1e-11 and error_unitarity<1e-11
assert error_projector_unitarity<1e-11 and error_exact_block<1e-11
n=8
expression=Fraction(23,48)*4**n-Fraction(3,2)*2**n+Fraction(4,3)
ceil=(expression.numerator+expression.denominator-1)//expression.denominator
assert ceil==31020
result={'certificate':'E47-SECTOR-QSD-20261201','carrier_dim':125,'padded_carrier_dim':128,
        'dilation_dim':256,'qubits':8,'casimir_sector_count':7,
        'distinct_controlled_rotations':len(set(lam)),
        'projector_rank':47,'complement_rank':78,'rotations':rotations,
        'structured_vs_dilation_norm':error_structured,'dilation_unitarity_norm':error_unitarity,
        'projector_unitarity_norm':error_projector_unitarity,'projector_block_error_norm':error_exact_block,
        'qsd_bound_expression':str(expression),'generic_qsd_bound_cx_per_unitary':ceil,
        'generic_qsd_bound_cx_220':ceil*220,
        'qsd_status':'analytic generic upper bound only; no executed Qiskit transpilation',
        'simulation':'NumPy complex state vector; no physical device'}
print(json.dumps(result,indent=2,sort_keys=True))
