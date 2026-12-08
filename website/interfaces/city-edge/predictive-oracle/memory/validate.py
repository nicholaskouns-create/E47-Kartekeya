import numpy as np, sympy as sp, json, time
from pathlib import Path
from math import prod
rng=np.random.default_rng(47); out=Path(__file__).parent
checks={}; d=78; r=47; poles=np.arange(1,d+1,dtype=object)
c=[1]
for lam in poles:
    a=[0]*(len(c)+1)
    for j,v in enumerate(c): a[j]-=int(lam)*v; a[j+1]+=v
    c=a
x=sp.Symbol('x'); cp=sp.diag(*map(int,poles)).charpoly(x).all_coeffs()
checks['independent_charpoly']=list(map(int,cp[::-1]))==c
checks['cayley_hamilton_all_eigenvalues']=all(sum(a*int(p)**j for j,a in enumerate(c))==0 for p in poles)
B=rng.integers(-2,3,(r,d)).astype(object); G=rng.integers(-2,3,(d,r)).astype(object); B[0,:]=1; G[:,0]=1
powers=[np.ones(d,dtype=object)]
for i in range(d+12): powers.append(powers[-1]*poles)
M=[(B*p)@G for p in powers]
for k in range(13):
    total=sum((c[j]*M[k+j] for j in range(d+1)),np.zeros((r,r),dtype=object))
    checks[f'kernel_recurrence_{k}']=not np.any(total)
p=1009; V=np.array([[pow(int(l),i,p) for l in poles] for i in range(d)],dtype=np.int64)
H=(V@V.T)%p
rank=0
for j in range(d):
    nz=np.flatnonzero(H[rank:,j])
    if not len(nz): continue
    k=rank+int(nz[0]); H[[rank,k]]=H[[k,rank]]; H[rank]=(H[rank]*pow(int(H[rank,j]),-1,p))%p
    for i in range(rank+1,d): H[i]=(H[i]-H[i,j]*H[rank])%p
    rank+=1
checks['minimal_scalar_hankel_rank_78']=rank==d
A=np.diag(np.arange(r,dtype=object)%3-1); y=rng.integers(-1,2,r).astype(object); z=rng.integers(-1,2,d).astype(object)
ys=[y]; ws=[]
for t in range(d+9):
    w=B@z; ws.append(w); y,z=A@y+w,G@y+poles*z; ys.append(y)
R=[sum((c[j]*M[j-1-i] for j in range(i+1,d+1)),np.zeros((r,r),dtype=object)) for i in range(d)]
for t in range(9):
    lhs=sum((c[j]*ws[t+j] for j in range(d+1)),np.zeros(r,dtype=object))
    rhs=sum((R[i]@ys[t+i] for i in range(d)),np.zeros(r,dtype=object))
    checks[f'finite_output_recurrence_{t}']=np.array_equal(lhs,rhs)
assert all(checks.values()),checks
D=np.arange(1,79)/100; W=rng.normal(size=(r,d)); W/=np.linalg.norm(W,2)
psi=rng.normal(size=(64,256))+1j*rng.normal(size=(64,256)); psi[47:]=0; psi/=np.linalg.norm(psi,axis=0)
qrows=[]
for k in [0,1,2,5,12,47,78,100]:
    T=np.zeros((64,64)); T[:r,:r]=(W*D**k)@W.T
    e,U=np.linalg.eigh(T); defect=(U*np.sqrt(np.maximum(0,1-e*e)))@U.T
    unitary=np.block([[T,defect],[defect,-T]])
    start=np.vstack([psi,np.zeros_like(psi)]); result=unitary@start
    norm=float(np.max(abs(np.sum(abs(result)**2,axis=0)-1)))
    resid=float(np.linalg.norm(unitary.T@unitary-np.eye(128),2)); err=float(np.max(np.linalg.norm(result[:64]-T@psi,axis=0)))
    prob=float(np.max(abs(np.sum(abs(result[:64])**2,axis=0)-np.sum(abs(T@psi)**2,axis=0))))
    bound=.78**k; op=float(np.linalg.norm(T,2)); assert op<=bound+1e-12 and max(norm,resid,err,prob)<1e-12
    qrows.append(dict(k=k,operator_norm=op,bound=bound,unitarity_residual=resid,state_norm_error=norm,block_error=err,probability_error=prob))
receipt=dict(exact_assertions=len(checks),exact_checks=checks,kernel_matrix_entries_checked=13*47**2,output_coordinates_checked=9*47,scalar_hankel_rank=rank,quantum_state_tests=len(qrows)*256,quantum_qubits=7,quantum_rows=qrows,characteristic_coefficients_ascending=[str(i) for i in c],scope='Synthetic exact integer model, stable numerical quantum dilation; no physical hardware or compiler execution.')
(out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n'); print(json.dumps({k:v for k,v in receipt.items() if k!='characteristic_coefficients_ascending'},indent=2))
