import numpy as np, json, hashlib, platform, sys
from pathlib import Path
from itertools import product
import statsmodels, statsmodels.api as sm
from scipy.linalg import eigh
out=Path(__file__).parent
rng=np.random.default_rng(47)
# E1: exact polynomial and representation on unnormalized spin basis.
addr=list(product(range(5),repeat=3)); ix={a:i for i,a in enumerate(addr)}
E=np.zeros((125,125),dtype=object); Fm=E.copy(); M=E.copy(); I=np.eye(125,dtype=object)
for i,a in enumerate(addr):
 M[i,i]=sum(a)-6
 for k in range(3):
  if a[k]<4:
   b=list(a);b[k]+=1; E[ix[tuple(b)],i]=4-a[k]
  if a[k]>0:
   b=list(a);b[k]-=1; Fm[ix[tuple(b)],i]=a[k]
C=M@M+M+Fm@E; K=(C-6*I)@(C-30*I)
B=I.copy()
for c in [0,2,12,20,31,42]:B=B@(C-c*I)
q=1814400
checks={}
checks['commutator']=np.array_equal(E@Fm-Fm@E,2*M)
checks['idempotence']=np.array_equal(B@B,q*B)
checks['annihilation']=not np.any(K@B)
checks['trace']=int(np.trace(B))==47*q
checks['oracle_involution']=np.array_equal((q*I-2*B)@(q*I-2*B),q*q*I)
# Exact general block model, not assumed to close.
A=rng.integers(-1,2,(47,47)).astype(object); G=rng.integers(-1,2,(78,47)).astype(object); D=rng.integers(-1,2,(78,78)).astype(object); H=rng.integers(-1,2,(47,78)).astype(object)
y0=rng.integers(-2,3,47).astype(object); z0=rng.integers(-2,3,78).astype(object)
y=[y0]; z=z0; powers=[np.eye(78,dtype=object)]
for j in range(7):powers.append(powers[-1]@D)
for t in range(8):
 yn=A@y[-1]+H@z
 mem=A@y[-1]+H@powers[t]@z0
 for k in range(t):mem+=H@powers[t-1-k]@G@y[k]
 checks[f'memory_t{t+1}']=np.array_equal(yn,mem)
 z=G@y[-1]+D@z;y.append(yn)
# exact autonomous closure, including nonzero G
L=np.block([[A,np.zeros((47,78),dtype=object)],[G,D]])
W=np.concatenate([y0,z0]); v=y0.copy()
for t in range(8):
 W=L@W;v=A@v;checks[f'closure_t{t+1}']=np.array_equal(W[:47],v)
assert all(checks.values())
# reconstruct physical orthonormal spin representation independently
Jp=np.diag(np.sqrt([4,6,6,4]),1); Jm=Jp.T; Jz=np.diag([2,1,0,-1,-2]); Jx=(Jp+Jm)/2; Jy=(Jp-Jm)/(2j); I5=np.eye(5)
C2=np.zeros((125,125),complex)
for J in [Jx,Jy,Jz]:
 T=np.kron(np.kron(J,I5),I5)+np.kron(np.kron(I5,J),I5)+np.kron(np.kron(I5,I5),J);C2+=T@T
s,V=eigh(C2.real); mask=np.isclose(s,6)|np.isclose(s,30); U=V[:,mask]; W=V[:,~mask]; P=U@U.T; R=np.column_stack([U,W]);assert mask.sum()==47
# E2: 2000 held-out synthetic initial conditions, stable linear coupled F, 12 horizons.
F=rng.normal(size=(125,125));F*=.85/np.linalg.norm(F,2); A=F[:47,:47]; H=F[:47,47:]; G=F[47:,:47]; D=F[47:,47:]
# fit transition from 125 independent calibration vectors in product coordinates
train=R; targets=R@F; Ffit=R.T@(targets@np.linalg.inv(train))@R
X=rng.normal(size=(125,2000)); X/=np.linalg.norm(X,axis=0); full=X.copy(); yy=[X[:47].copy()]; z0=X[47:]; auto=yy[0].copy(); powD=[np.eye(78)]
for t in range(11):powD.append(powD[-1]@D)
errs=[]; aut=[]
for t in range(12):
 full=F@full; auto=A@auto; nxt=A@yy[-1]+H@powD[t]@z0
 for k in range(t):nxt+=H@powD[t-1-k]@G@yy[k]
 yy.append(nxt);errs.append(float(np.max(np.linalg.norm(nxt-full[:47],axis=0))));aut.append(float(np.sqrt(np.mean((auto-full[:47])**2))))
assert max(errs)<1e-12
# membership oracle ancilla simulation for 2000 arbitrary complex product states
psi=rng.normal(size=(125,2000))+1j*rng.normal(size=(125,2000));psi/=np.linalg.norm(psi,axis=0); O=np.eye(125)-2*P; marked=O@psi
zero=(psi+marked)/2;one=(psi-marked)/2
p1=np.sum(abs(one)**2,axis=0); ref=np.sum(abs(U.T@psi)**2,axis=0)
qerr=float(np.max(abs(p1-ref))); qnorm=float(np.max(abs(np.sum(abs(zero)**2+abs(one)**2,axis=0)-1)));assert max(qerr,qnorm)<1e-12
# E3 external historical data. Freeze split and parameters; 125 past annual counts, newest first.
data=sm.datasets.sunspots.load_pandas().data; vals=data.SUNACTIVITY.to_numpy(); years=data.YEAR.to_numpy().astype(int); data.to_csv(out/'sunspots.csv',index=False)
X=np.array([vals[t-125:t][::-1] for t in range(125,len(vals))]); Y=vals[125:]; yr=years[125:]; tr=yr<=1948; te=~tr
mu=float(X[tr].mean()); sd=float(X[tr].std()); XX=(X-mu)/sd; YN=(Y-mu)/sd
# fixed ridge, intercept via centering training design and target, alpha=1
from sklearn.linear_model import Ridge
preds={}; preds['persistence']=X[te,0];preds['11_year_seasonal']=X[te,10]
for name,features in [('full125',XX),('E47',XX@U),('Q78',XX@W)]:
 model=Ridge(alpha=1).fit(features[tr],YN[tr]);preds[name]=model.predict(features[te])*sd+mu
# no claim that E47 is optimal. Compare a rank-47 PCA baseline fitted on train only.
from sklearn.decomposition import PCA
pca=PCA(n_components=47).fit(XX[tr]); Z=pca.transform(XX);preds['PCA47']=Ridge(alpha=1).fit(Z[tr],YN[tr]).predict(Z[te])*sd+mu
# Domain-adapted carrier: map newest 47 lag coordinates to E47 via the orthogonal spectral basis R.
# Within the protected sector, choose lag count using ONLY chronological training validation.
# Candidate lags fixed in advance; final test never participates in selection.
train_ix=np.flatnonzero(tr); cut=92; early=train_ix[:cut]; late=train_ix[cut:]; candidates=[3,6,11,12,24,36,47]
validation={}
for k in candidates:
    mm=Ridge(alpha=1).fit(XX[early,:k],YN[early]); validation[k]=float(np.sqrt(np.mean((mm.predict(XX[late,:k])*sd+mu-Y[late])**2)))
best=min(validation,key=validation.get)
encoded=XX@R.T; recovered=encoded@U
assert np.max(abs(recovered-XX[:,:47]))<1e-12
model=Ridge(alpha=1).fit(recovered[tr,:best],YN[tr]);preds['aligned_E47']=model.predict(recovered[te,:best])*sd+mu
base=Ridge(alpha=1).fit(XX[tr,:best],YN[tr]);preds['matched_lag_ridge']=base.predict(XX[te,:best])*sd+mu
assert np.max(abs(preds['aligned_E47']-preds['matched_lag_ridge']))<1e-9
metrics={k:{'rmse':float(np.sqrt(np.mean((v-Y[te])**2))),'mae':float(np.mean(abs(v-Y[te])))} for k,v in preds.items()}
import csv
with (out/'forecasts.csv').open('w') as f:
 wr=csv.writer(f);wr.writerow(['year','observed',*preds]);wr.writerows(zip(yr[te],Y[te],*preds.values()))
r={'E1':{'assertions':len(checks),'all_pass':all(checks.values()),'checks':checks,'rank':47,'exact_denominator':q},'E2':{'trajectories':2000,'horizons':12,'state_horizon_comparisons':24000,'max_memory_error':max(errs),'memory_error_by_horizon':errs,'autonomous_rmse_by_horizon':aut,'fit_error':float(np.max(abs(Ffit-F))),'quantum_states':2000,'quantum_probability_error':qerr,'quantum_norm_error':qnorm,'projector_idempotence_error':float(np.linalg.norm(P@P-P,2))},'E3':{'data':'statsmodels sunspots annual 1700–2008, historical vintage','train_years':[int(yr[tr][0]),int(yr[tr][-1])],'test_years':[int(yr[te][0]),int(yr[te][-1])],'train_n':int(sum(tr)),'test_n':int(sum(te)),'lag':125,'ridge_alpha':1,'aligned_encoding':{'selected_lags':best,'train_validation_rmse':validation,'max_matched_baseline_difference':float(np.max(abs(preds['aligned_E47']-preds['matched_lag_ridge'])))},'metrics':metrics,'sha256_csv':hashlib.sha256((out/'sunspots.csv').read_bytes()).hexdigest()},'E4':{'status':'not executed','reason':'no physical experiment or future measurement available in this run'},'environment':{'python':sys.version,'numpy':np.__version__,'statsmodels':statsmodels.__version__,'platform':platform.platform()}}
(out/'receipt.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
