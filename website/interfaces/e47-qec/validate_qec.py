"""E47 spectral error correction: NumPy spin-2 / 47-code / Knill-Laflamme test.
Run: python validate_qec.py (NumPy). Classical simulation only.
"""
import numpy as np
j=2; m=np.arange(2,-3,-1); I5=np.eye(5); I=np.eye(125,dtype=complex)
Jz=np.diag(m).astype(complex); Jp=np.zeros((5,5),complex)
for k,x in enumerate(m):
    if x<j: Jp[k-1,k]=np.sqrt(j*(j+1)-x*(x+1))
Jx=(Jp+Jp.conj().T)/2; Jy=(Jp-Jp.conj().T)/(2j*1j) if False else (Jp-Jp.conj().T)/(2*1j)
def emb(A,i):
    ops=[I5,I5,I5];ops[i]=A
    return np.kron(np.kron(*ops[:2]),ops[2])
Js=[sum((emb(J,i) for i in range(3)),np.zeros((125,125),complex)) for J in (Jx,Jy,Jz)]
C=sum((J@J for J in Js),np.zeros((125,125),complex))
l,V=np.linalg.eigh(C)
counts={k:int(np.sum(abs(l-k)<1e-7)) for k in [0,2,6,12,20,30,42]}
assert counts=={0:1,2:9,6:25,12:28,20:27,30:22,42:13}
K=(C-6*I)@(C-30*I); H=K@K
mask=(abs(l-6)<1e-7)|(abs(l-30)<1e-7)
V0=V[:,mask]; V1=V[:,~mask]; P=V0@V0.conj().T; Q=I-P
W=V1[:,:47]@V0.conj().T; R=W@W.conj().T; Q0=Q-R
assert V0.shape==(125,47) and V1.shape==(125,78)
errors={
 "HP":np.linalg.norm(H@P),
 "P²=P":np.linalg.norm(P@P-P),
 "W†W=P":np.linalg.norm(W.conj().T@W-P),
 "PW=0":np.linalg.norm(P@W),
 "KL cross":np.linalg.norm(P@W@P),
 "KL diagonal":np.linalg.norm(P@W.conj().T@W@P-P),
 "recovery completeness":np.linalg.norm(P+R+Q0-I)
}
rng=np.random.default_rng(47); A=rng.normal(size=(47,47))+1j*rng.normal(size=(47,47))
rho=V0@(A@A.conj().T)@V0.conj().T; rho=rho/np.trace(rho)
rho0=V0[:,0:1]@V0[:,0:1].conj().T
p=0.3; noisy=(1-p)*rho+p*W@rho@W.conj().T
recovered=P@noisy@P+W.conj().T@noisy@W+np.trace(Q0@noisy)*rho0
errors["recovery"]=np.linalg.norm(recovered-rho)
errors["trace"]=abs(np.trace(recovered)-1)
e=np.rint(np.linalg.eigvalsh(H)).astype(int)
assert np.count_nonzero(e==0)==47 and min(e[e>0])==11664 and max(e)==186624
assert max(errors.values())<1e-7, errors
print("PASS E47 spin-2, Knill-Laflamme and channel recovery")
for name,val in errors.items(): print(f"{name}: {val:.3e}")
print("gap=11664; maximum=186624; protected=47/125")
