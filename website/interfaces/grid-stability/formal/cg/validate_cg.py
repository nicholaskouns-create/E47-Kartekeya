"""Exact CG reconstruction in the orthonormal spin basis, spectral and Euler witnesses."""
import itertools,json,math,hashlib
from pathlib import Path
from fractions import Fraction as F
import sympy as S
from sympy.physics.wigner import clebsch_gordan
import numpy as np
ROOT=Path(__file__).resolve().parent
def run():
    unc=list(itertools.product(range(2,-3,-1),repeat=3)); idx={a:i for i,a in enumerate(unc)}
    labels=[(L,J,M) for L in range(5) for J in range(abs(L-2),L+3) for M in range(-J,J+1)]
    Jp=S.MutableSparseMatrix(125,125,{});Z=S.diag(*map(sum,unc));I=S.eye(125)
    for j,s in enumerate(unc):
        for a,m in enumerate(s):
            if m<2:
                t=list(s);t[a]+=1;Jp[idx[tuple(t)],j]=S.sqrt(6-m*(m+1))
    C=S.SparseMatrix(Jp.T*Jp+Z*Z+Z);K=S.SparseMatrix((C-6*I)*(C-30*I))
    B=S.MutableSparseMatrix(125,125,{})
    for col,(L,J,M) in enumerate(labels):
        for row,(m1,m2,m3) in enumerate(unc):
            if m1+m2+m3==M and abs(m1+m2)<=L:
                B[row,col]=clebsch_gordan(2,2,L,m1,m2,m1+m2)*clebsch_gordan(L,2,J,m1+m2,m3,M)
    B=S.SparseMatrix(B);lam=[J*(J+1) for L,J,M in labels];kval=[(c-6)*(c-30) for c in lam];sel=[i for i,k in enumerate(kval) if k==0];E=B[:,sel]
    def zero(A):return all(S.simplify(v)==0 for v in A.todok().values())
    assert len(labels)==125 and len(sel)==47
    assert zero(S.SparseMatrix(B.T*B-I)) and zero(S.SparseMatrix(C*B-B*S.diag(*lam)))
    assert zero(S.SparseMatrix(K*B-B*S.diag(*kval))) and zero(S.SparseMatrix(K*E))
    P=S.SparseMatrix(E*E.T).applyfunc(S.simplify)
    assert zero(S.SparseMatrix(P*P-P)) and S.trace(P)==47
    pos=sorted(set(k*k for k in kval if k));d,m=pos[0],pos[-1];q=F(m-d,m+d);eps=F(2,m+d)
    assert q==F(15,17) and F(m,d)==16
    factors=[1-eps*k*k for k in kval];assert min(factors)==-q and max(abs(factors[i]) for i,k in enumerate(kval) if k)==q
    # A five-step nonstationary exact projector: annihilate each distinct positive eigenvalue.
    annihilator=[math.prod(1-F(k*k,a) for a in pos) for k in kval]
    assert annihilator==[int(k==0) for k in kval]
    bn=np.array(B,float);kn=np.array(K,float);keep=np.array([k==0 for k in kval]);f=np.array(factors,float)
    eig=np.linalg.eigvalsh(kn@kn);positive=eig[eig>1e-6];assert abs(positive.min()-d)<1e-6 and abs(positive.max()-m)<1e-6
    rng=np.random.default_rng(47);runs=[]
    for _ in range(8):
        a=rng.normal(size=125)+1j*rng.normal(size=125);a/=np.linalg.norm(a);x=a.copy();e0=float(np.linalg.norm(x[~keep]));obs=[]
        for n in range(221):
            en=float(np.linalg.norm(x[~keep]));bound=float(q**n)*e0;assert en<=bound*(1+1e-12)
            if n in (0,1,10,60,120,219,220):obs.append({'n':n,'error':en,'bound':bound})
            x=f*x
        runs.append({'samples':obs,'observed_last_ratio':obs[-1]['error']/obs[-2]['error']})
    x=F(1,2);energy=x*x;witness=[]
    for n in range(6):
        assert abs(x)<=q**n/2 and x*x<=energy
        witness.append({'n':n,'error':str(abs(x)),'energy':str(x*x)});energy=x*x;x=q*F(3,4)*min(1,abs(x))*x
    G=(bn*f)@bn.T;G7=np.eye(128);G7[:125,:125]=G;v,U=np.linalg.eigh(G7);R=(U*np.sqrt(np.maximum(0,1-v*v)))@U.T;D=np.block([[G7,R],[R,-G7]]);unit=float(np.linalg.norm(D.T@D-np.eye(256),2));assert unit<1e-12
    def matrix(A):return {'shape':list(A.shape),'entries':[[i,j,str(S.simplify(v))] for (i,j),v in sorted(A.todok().items()) if v!=0]}
    mats={'schema':'e47-sequential-cg-exact-v1','uncoupled_basis':unc,'coupled_basis_L_J_M':labels,'C':matrix(C),'K':matrix(K),'CG_basis':matrix(B),'kernel_basis':matrix(E),'P':matrix(P)}
    raw=json.dumps(mats,separators=(',',':'))+'\n';(ROOT/'cg-matrices.json').write_text(raw)
    rec={'status':'PASS','exact_checks':['B^T B=I','CB=B diag(J(J+1))','KB=B diag(k)','KE=0','P^2=P','tr(P)=47'],'dimension':125,'rank_K':78,'kernel_dimension':47,'multiplicities':[sum(J==j for L,J,M in labels)//(2*j+1) for j in range(7)],'spectral_dimensions':[lam.count(j*(j+1)) for j in range(7)],'positive_H_g1':pos,'gap_g1':d,'top_g1':m,'condition_number':16,'epsilon_g1':str(eps),'epsilon_general':'1/(99144*g), g>0','q':str(q),'endpoint_factors':[str(1-eps*d),str(1-eps*m)],'observed_positive_extremes':[float(positive.min()),float(positive.max())],'random_trials':runs,'exact_euler_witness':witness,'five_step_annihilator':'PASS (individual factors need not be nonexpansive)','quantum_dilation_qubits':8,'unitarity_residual':unit,'matrix_sha256':hashlib.sha256(raw.encode()).hexdigest()}
    (ROOT/'cg-receipt.json').write_text(json.dumps(rec,indent=2)+'\n');return rec
if __name__=='__main__': print(json.dumps(run(),indent=2))
