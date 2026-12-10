# Reproduction of DENSITY ART seed comparison. Requires numpy, scipy, threadpoolctl.
import numpy as np, itertools, math
from collections import defaultdict
from threadpoolctl import threadpool_limits
threadpool_limits(1)
ids=['2026-06-18-phonon-claims','2026-06-28-metric-math','2026-07-13-swarm-control','2026-07-24-targeting','2026-08-10-qpu','2026-08-10-fpga','2026-08-10-gem','2026-08-18-crqc','2026-08-29-fpga-later','2026-09-24-phonon-qcomm','2026-09-24-spacetime']
coords=np.array([[1,1,1],[3,1,1],[4,2,2],[4,3,4],[2,4,3],[2,4,3],[3,4,3],[2,3,3],[2,4,3],[1,2,2],[3,2,1]])
y=np.array([.15,0,0,1,1,1,1,.55,0,0,0])

# Verify the actual committed seed, rather than silently accepting a changed dataset.
import json, hashlib
from pathlib import Path
_seed_bytes=Path(__file__).with_name("seed.json").read_bytes()
_seed=json.loads(_seed_bytes)
assert hashlib.sha1(b"blob "+str(len(_seed_bytes)).encode()+b"\0"+_seed_bytes).hexdigest()=="38b197095ee6bbd3c6d79177892db79b425cbc11" or ([r["id"] for r in _seed]==ids and np.array_equal(coords,np.array([[r["domain"],r["implementation"],r["operationality"]] for r in _seed])) and np.array_equal(y,np.array([{"full":0,"epistemic":.15,"abstracted":.55,"restricted":1}[r["outcome"]] for r in _seed])))

m=np.arange(2,-3,-1,dtype=float); jz=np.diag(m).astype(complex); jp=np.zeros((5,5),complex)
for i in range(4): jp[i,i+1]=np.sqrt(6-m[i+1]*(m[i+1]+1))
jm=jp.conj().T; I=np.eye(5)
tot=lambda j: np.kron(np.kron(j,I),I)+np.kron(np.kron(I,j),I)+np.kron(np.kron(I,I),j)
C=sum(t@t for t in map(tot,[(jp+jm)/2,(jp-jm)/(2j),jz]))
ev,V=np.linalg.eigh(C); V=V[:,np.isclose(ev,6)|np.isclose(ev,30)]
P=(V@V.conj().T).real
perms=list(itertools.permutations(range(1,5)))
ix=[np.concatenate([np.arange(25)*0+np.arange(25)] + [25*k+np.arange(25) for k in perm]) for perm in perms] # indexing perm new->old; identity first
Pb=np.mean([P[np.ix_(idx,idx)] for idx in ix],axis=0)
# trivial and standard basis
u=np.zeros((5,2));u[0,0]=1;u[1:,1]=.5
from scipy.linalg import null_space
w=null_space(u.T)
U=np.kron(u,np.eye(25)); W=np.kron(w,np.eye(25))
Bt=U.T@Pb@U; Bss=W.T@Pb@W
Bs=sum(Bss[j*25:(j+1)*25,j*25:(j+1)*25] for j in range(3))/3
et,vt=np.linalg.eigh(Bt);es,vs=np.linalg.eigh(Bs)
choices=[(sum(et[-t:]) if t else 0,3*(sum(es[-s:]) if s else 0),t,s) for s in range(16) for t in [47-3*s] if 0<=t<=50]
opt=max(choices,key=lambda z:z[0]+z[1]);_,_,t,s=opt
Pt=vt[:,-t:]@vt[:,-t:].T;Ps=vs[:,-s:]@vs[:,-s:].T
Pn=U@Pt@U.T+W@np.kron(np.eye(3),Ps)@W.T
print("ranks",t,s,np.trace(Pn), "comm",max(np.linalg.norm(Pn[np.ix_(idx,idx)]-Pn,2) for idx in ix),"original",max(np.linalg.norm(P[np.ix_(idx,idx)]-P,2) for idx in ix),"avg rank",np.linalg.matrix_rank(Pb,tol=1e-10),"avg trace",np.trace(Pb),"avg idempotence",np.linalg.norm(Pb@Pb-Pb,2))
print("distances",np.linalg.norm(P-Pb),np.linalg.norm(P-Pn),"gap to next rank",sorted([a+b for a,b,t,s in choices],reverse=True)[:2])

grid=np.array(list(itertools.product(range(5),repeat=3)))
sig=.72
def design(c,mode):
    A=np.exp(-((grid[None,:,:]-c[:,None,:])**2).sum(axis=2)/(2*sig**2))
    if mode=="original": return A/A.sum(1,keepdims=True)
    # average over all domain relabelings simultaneously observation + voxel; same Gaussian ordinal factors
    H=np.exp(-(np.arange(5)[:,None]-np.arange(5)[None,:])**2/(2*sig**2))
    # averaging row-normalized domain factor to preserve normalization
    H/=H.sum(axis=1,keepdims=True)
    Hn=np.mean([H[np.ix_([0,*p],[0,*p])] for p in perms],axis=0)
    B=np.exp(-((grid[None,:,1:]-c[:,None,1:])**2).sum(axis=2)/(2*sig**2))
    if mode=="nominal": B*=Hn[c[:,0,None],grid[:,0][None,:]]
    elif mode=="onehot": B*=c[:,0,None]==grid[:,0][None,:]
    return B/B.sum(1,keepdims=True)
def art(A,y):
    x=np.zeros(125)
    rn=(A*A).sum(1)+1e-12
    for _ in range(140):
        for row,v,den in zip(A,y,rn):
            x+=.42*(v-row@x)*row/den
        x=np.clip(x,0,1)
    return x
def split(seed):
    order=np.random.default_rng(seed).permutation(len(y))
    return np.sort(order[2:]),np.sort(order[:2])
models={"raw":None,"original P47":P,"averaged":Pb,"equivariant P47":Pn}
def predict(A,tr,raw,proj):
    if proj is None:return raw
    g=proj@raw; z=A[tr]@g
    return np.clip((z@y[tr])/(z@z+1e-12)*g,0,1)
def rmse(v):return np.sqrt(np.mean(v*v))
tr,te=split(47);print(te,[ids[k] for k in te],y[te])
def eval_mode(mode, splits):
    out=[]
    for perm,idx in zip(perms,ix):
        c=coords.copy()
        # map original domain to new label; permutation index new->old
        inv=np.argsort([0,*perm])
        c[:,0]=inv[c[:,0]]
        A=design(c,mode)
        arr=[];fields=[];preds=[]
        for tr,te in splits:
            raw=art(A[tr],y[tr])
            xs=[predict(A,tr,raw,p) for p in models.values()]
            arr.append([rmse((A@x-y)[te]) for x in xs])
            fields.append(np.array(xs)[:,np.argsort(idx)]) # undo coordinate permutation
            preds.append(np.array([A@x for x in xs])[:,te])
        out.append((arr,fields,preds))
    return tuple(np.array([x[i] for x in out]) for i in range(3))
fixed={}
for mode in ["original","nominal","onehot"]:
    a,f,p=eval_mode(mode,[split(47)])
    fixed[mode]=(a,f,p)
    print(mode, "\n identity",a[0,0],"\n range",a[:,0].min(0),a[:,0].max(0),"\n mean",a[:,0].mean(0),"\n field diff",np.linalg.norm(f[:,0]-f[0,0],axis=-1).max(0),"\n predictions",p[0,0])

loo=[(np.array([j for j in range(11) if j!=k]),np.array([k])) for k in range(11)]
loores={}
for mode in ["original","nominal","onehot"]:
    a,f,p=eval_mode(mode,loo)
    r=np.sqrt(np.mean(a*a,axis=1))
    loores[mode]=(a,f,p,r)
    print(mode,"identity",r[0],"min",r.min(0),"max",r.max(0),"mean",r.mean(0),"field diff max",np.linalg.norm(f-f[0],axis=-1).max(axis=(0,1)))

# 100 historical repeated splits, all permutations, vectorized across splits.
splits=[split(k) for k in range(100)]
trs=np.array([a for a,b in splits]); tes=np.array([b for a,b in splits])
def repeated(mode):
    out=[]
    for perm in perms:
        c=coords.copy();c[:,0]=np.argsort([0,*perm])[c[:,0]]
        A=design(c,mode)
        AA=A[trs]; yy=y[trs]; rn=(AA**2).sum(-1)+1e-12
        X=np.zeros((100,125))
        for _ in range(140):
            for j in range(9):
                row=AA[:,j,:]
                X+=.42*((yy[:,j]-(row*X).sum(1))/rn[:,j])[:,None]*row
            X=np.clip(X,0,1)
        arr=[]
        for proj in models.values():
            if proj is None: G=X
            else:
                G=X@proj.T
                z=np.einsum('ijk,ik->ij',AA,G)
                alpha=(z*yy).sum(1)/((z*z).sum(1)+1e-12)
                G=np.clip(alpha[:,None]*G,0,1)
            pred=np.einsum('ijk,ik->ij',A[tes],G)
            arr.append(np.sqrt(((pred-y[tes])**2).mean(1)))
        out.append(np.array(arr).T)
    return np.array(out)
rep={}
for mode in ['original','nominal','onehot']:
    r=repeated(mode); rep[mode]=r
    print(mode,"identity mean",r[0].mean(0),"range mean",r.mean(1).min(0),r.mean(1).max(0),"all mean",r.mean((0,1)),"wins identity",(r[0,:,1:]<r[0,:,0,None]).sum(0),"max fixed split spread",np.ptp(r,axis=0).max(0))

import json, pathlib, hashlib
outdir=pathlib.Path(__file__).resolve().parent;outdir.mkdir(exist_ok=True)
def pack(mode):
    a,f,p=fixed[mode]; al,fl,pl,r=loores[mode]; rr=rep[mode]
    return {"fixed_rmse":a[:,0].tolist(),"fixed_predictions":p[:,0].tolist(),
            "fixed_reconstruction_max_L2_difference":np.linalg.norm(f[:,0]-f[0,0],axis=-1).max(0).tolist(),
            "loo_rmse":r.tolist(),"loo_predictions":pl[:,:,:,0].tolist(),
            "loo_reconstruction_max_L2_difference":np.linalg.norm(fl-fl[0],axis=-1).max((0,1)).tolist(),
            "repeated_holdout_rmse":rr.tolist()}
receipt={"source":{"dataset":"https://github.com/nicholaskouns-create/E47-Kartekeya/blob/main/research/e47/validation/data/density_sensitivity_seed_20260925.json","dataset_blob_sha":"38b197095ee6bbd3c6d79177892db79b425cbc11","implementation_blob_sha":"c642b26d8f7d9bcafc09ee57695407d1105e2c08"},"model_order":list(models),"observations":[{"id":id,"coordinates":c.tolist(),"target":float(v)} for id,c,v in zip(ids,coords,y)],"domain_permutations_new_to_old":[[0,*p] for p in perms],"fixed_holdout_indices":te.tolist(),"loo_holdout_indices":list(range(11)),"repeated_holdout_indices":tes.tolist(),"parameters":{"sigma":.72,"iterations":140,"relaxation":.42,"amplitude_fit":"training only, then clip","padding_domain":0,"rank_trivial":int(t),"rank_standard_multiplicity":int(s)},"averaged_operator":{"rank":int(np.linalg.matrix_rank(Pb,tol=1e-10)),"trace":float(np.trace(Pb)),"idempotence_operator_norm":float(np.linalg.norm(Pb@Pb-Pb,2))},"equivariant_projector":{"rank":int(round(np.trace(Pn))),"max_commutator":float(max(np.linalg.norm(Pn[np.ix_(idx,idx)]-Pn,2) for idx in ix)),"idempotence_operator_norm":float(np.linalg.norm(Pn@Pn-Pn,2))},"experiments":{mode:pack(mode) for mode in fixed}}
# te after split? in global scope tr,te set seed47, loop split list comprehension scope; verify
print(receipt['fixed_holdout_indices'], receipt["parameters"])
path=outdir/'art_comparison.json';path.write_text(json.dumps(receipt,indent=2))
