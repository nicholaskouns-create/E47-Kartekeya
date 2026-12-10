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
import json, pathlib
from collections import Counter
epoch_names=['2026-06','2026-07','2026-08a','2026-08b','2026-09']
epoch=np.array([0,0,1,1,2,2,2,2,3,4,4]); E=len(epoch_names)
assert [epoch_names[e] for e in epoch]==[r['epoch'] for r in _seed]
D=np.diff(np.eye(E),axis=0); L=D.T@D
kappas=[0,.1,1,10,100]; rhos=[.01,.1,1,10]
R={k: np.linalg.inv(np.eye(E)/E+k*L) for k in kappas}; R[None]=np.ones((E,E))
A=design(coords,'nominal'); B=A@Pn@A.T
ALL=np.arange(len(y)); loo=[(ALL[ALL!=i],np.array([i])) for i in ALL]
repeated=[split(k) for k in range(100)]
blocked=[(ALL[epoch!=e],ALL[epoch==e]) for e in range(E)]
forward=[(ALL[epoch<e],ALL[epoch==e]) for e in range(1,E)]
groups=[(int(e),*map(int,c)) for e,c in zip(epoch,coords)]
def ker(B,k):return B*R[k][np.ix_(epoch,epoch)]
def fit(A,B,tr,te,k,rho):
    K=ker(B,k); lam=rho*np.mean(np.diag(B)[tr]); beta=np.linalg.solve(K[np.ix_(tr,tr)]+lam*np.eye(len(tr)),y[tr])
    pred=K[np.ix_(te,tr)]@beta
    fields=R[k][:,epoch[tr]]@(beta[:,None]*(A[tr]@Pn))
    return pred,fields,float(lam)
def tune(B,tr,temporal):
    opts=[(k,r) for k in (kappas if temporal else [None]) for r in rhos]
    gr=list(dict.fromkeys(groups[i] for i in tr)); folds=[(np.array([i for i in tr if groups[i]!=g]),np.array([i for i in tr if groups[i]==g])) for g in gr]; folds=[(a,b) for a,b in folds if len(a)]
    if not folds:return (1 if temporal else None,.1)
    def risk(opt):
        k,r=opt; K=ker(B,k); errs=[]
        for a,b in folds:
            lam=r*np.mean(np.diag(B)[a]); beta=np.linalg.solve(K[np.ix_(a,a)]+lam*np.eye(len(a)),y[a]); errs.extend((np.clip(K[np.ix_(b,a)]@beta,0,1)-y[b])**2)
        return np.mean(errs)
    return min(opts,key=risk)
def evaluate(A,B,folds,kind):
    records=[]
    for tr,te in folds:
        if kind=='static fixed': k,r=None,.1
        elif kind=='temporal fixed': k,r=1,.1
        elif kind=='static nested': k,r=tune(B,tr,False)
        elif kind=='temporal nested': k,r=tune(B,tr,True)
        elif kind in ('raw ART','equivariant ART'):
            x=art(A[tr],y[tr]); x=predict(A,tr,x,None if kind=='raw ART' else Pn); pred=A[te]@x; fields=np.tile(x,(E,1)); k,r=None,None;lam=None
        else:raise ValueError(kind)
        if kind not in ('raw ART','equivariant ART'):pred,fields,lam=fit(A,B,tr,te,k,r)
        bounded=np.clip(pred,0,1)
        records.append(dict(train=tr.tolist(),test=te.tolist(),pred=bounded.tolist(),unclipped=pred.tolist(),target=y[te].tolist(),rmse=float(rmse(bounded-y[te])),kappa=k,rho=r,lam=lam,kernel_residual=float(np.linalg.norm(fields-fields@Pn)),fields=fields))
    return records
kinds=['raw ART','equivariant ART','static fixed','temporal fixed','static nested','temporal nested']
schemes={'original split':[(tr,te)],'leave one observation out':loo,'100 repeated splits':repeated,'leave one epoch out':blocked,'rolling origin':forward}
def summarize(rows):
    errors=np.concatenate([np.array(r['pred'])-r['target'] for r in rows]); unc=np.concatenate([np.array(r['unclipped'])-r['target'] for r in rows]); return dict(pooled_rmse=float(rmse(errors)),mean_fold_rmse=float(np.mean([r['rmse'] for r in rows])),unclipped_rmse=float(rmse(unc)),max_kernel_residual=max(r['kernel_residual'] for r in rows),hyperparameters={str(k):v for k,v in Counter((r['kappa'],r['rho']) for r in rows).items()})
results={}; details={}
for name,folds in schemes.items():
    results[name]={};details[name]={}
    for kind in kinds:
        rows=evaluate(A,B,folds,kind); results[name][kind]=summarize(rows);details[name][kind]=rows
    print(name, {kind:round(results[name][kind]['pooled_rmse'],6) for kind in kinds},flush=True)
max_field=0.;max_pred=0.;max_kernel=0.; max_tune_diff=0; max_ker_res=0.; ntests=0
for perm,idx in zip(perms,ix):
    c=coords.copy(); c[:,0]=np.argsort([0,*perm])[c[:,0]]; Ap=design(c,'nominal');Bp=Ap@Pn@Ap.T
    max_kernel=max(max_kernel,float(np.max(np.abs(Bp-B))))
    for name,folds in schemes.items():
        for kind in ['temporal fixed','temporal nested']:
            for (train,test),ref in zip(folds,details[name][kind]):
                k,r=ref['kappa'],ref['rho']; pr,fields,lam=fit(Ap,Bp,train,test,k,r)
                max_field=max(max_field,float(np.linalg.norm(fields[:,np.argsort(idx)]-ref['fields'])))
                max_pred=max(max_pred,float(np.max(np.abs(np.clip(pr,0,1)-ref['pred']))));max_ker_res=max(max_ker_res,float(np.linalg.norm(fields-fields@Pn)));ntests+=1
                if kind=='temporal nested' and name in ('original split','leave one observation out'):
                    max_tune_diff+=int(tune(Bp,train,True)!=(k,r))
print('permutation',ntests,max_field,max_pred,max_kernel,max_tune_diff,max_ker_res,flush=True)
full={}; collision=4
for k,r in [(None,.1),(0,.1),(.1,.1),(1,.1),(10,.1),(100,.1)]:
    pred,fields,lam=fit(A,B,ALL,ALL,k,r); probe=fields@A[collision]; changes=np.linalg.norm(np.diff(fields,axis=0),axis=1)
    full[str(k)]=dict(rho=r,lam=lam,probe=probe.tolist(),probe_bounded=np.clip(probe,0,1).tolist(),changes=changes.tolist(),in_sample_rmse=float(rmse(np.clip(pred,0,1)-y)),field_norms=np.linalg.norm(fields,axis=1).tolist(),kernel_residual=float(np.linalg.norm(fields-fields@Pn)),fields=fields.tolist())
    print('all-data',k, 'probe',np.round(probe,6),'changes',np.round(changes,6),'in sample',full[str(k)]['in_sample_rmse'],flush=True)
sensitivity={}
for k in [None,*kappas]:
    for r in rhos:
        vals={}
        for name,folds in schemes.items():
            errors=[]
            for train,test in folds:
                pr,_,_=fit(A,B,train,test,k,r);errors.extend(np.clip(pr,0,1)-y[test])
            vals[name]=float(rmse(np.array(errors)))
        sensitivity[str((k,r))]=vals
block_A=np.zeros((len(y),E*125))
for i,e in enumerate(epoch):block_A[i,e*125:(e+1)*125]=A[i]@Pn
rank=int(np.linalg.matrix_rank(block_A,tol=1e-10)); per_epoch=[int(np.linalg.matrix_rank((A[epoch==e]@Pn),tol=1e-10)) for e in range(E)]
print('rank',rank,per_epoch, 'nested fixed',[(k,details['original split'][k][0]['pred'],details['original split'][k][0]['kappa'],details['original split'][k][0]['rho']) for k in kinds],flush=True)
print('rolling',[(k,[(r['test'],r['rmse']) for r in details['rolling origin'][k]]) for k in kinds],flush=True)
print('mean repeated', {k:results['100 repeated splits'][k]['mean_fold_rmse'] for k in kinds},flush=True)
for a in details.values():
    for rows in a.values():
        for row in rows:row.pop('fields')
receipt=dict(source={'dataset_blob_sha':'38b197095ee6bbd3c6d79177892db79b425cbc11','original_code_blob_sha':'c642b26d8f7d9bcafc09ee57695407d1105e2c08','dataset_url':'https://github.com/nicholaskouns-create/E47-Kartekeya/blob/main/research/e47/validation/data/density_sensitivity_seed_20260925.json'},epoch_names=epoch_names,observations=[dict(id=i,coordinates=c.tolist(),epoch=epoch_names[e],target=float(v)) for i,c,e,v in zip(ids,coords,epoch,y)],projector={'rank':int(round(np.trace(Pn))),'trivial_rank':int(t),'standard_multiplicity_rank':int(s),'max_commutator':float(max(np.linalg.norm(Pn[np.ix_(idx,idx)]-Pn,2) for idx in ix))},temporal={'rank_per_slice':47,'total_dimension':235,'measurement_rank':rank,'rank_by_epoch':per_epoch,'unidentified_linear_dimensions':235-rank,'temporal_precision':'I/5 + kappa D^T D','lambda':'rho times mean training spatial-kernel diagonal','fixed_kappa':1,'fixed_rho':.1,'kappa_grid':kappas,'rho_grid':rhos,'inner_cv':'group by coordinate and epoch; training only','time_spacing':'ordinal epochs, equal adjacent penalty','prediction_clipping':'only scalar predictions; not latent fields for ridge models'},summaries=results,folds=details,all_data_descriptive=full,sensitivity=sensitivity,permutation={'permutations':24,'temporal_model_replays':ntests,'max_field_l2':max_field,'max_prediction_abs':max_pred,'max_spatial_kernel_difference':max_kernel,'independent_nested_reselection_mismatches':max_tune_diff,'max_rank_subspace_residual':max_ker_res})
# Same temporal regularization without compression; group-held-out duplicates.
Bfull=A@A.T
outergroups=list(dict.fromkeys(groups)); groupfolds=[(np.array([i for i in ALL if groups[i]!=g]),np.array([i for i in ALL if groups[i]==g])) for g in outergroups]
controls={}
for name,folds in {**schemes,'leave coordinate-epoch group out':groupfolds}.items():
    controls[name]={}
    for label,bb,temp,nested in [('full static fixed',Bfull,False,False),('full temporal fixed',Bfull,True,False),('full static nested',Bfull,False,True),('full temporal nested',Bfull,True,True),('rank47 static fixed',B,False,False),('rank47 temporal fixed',B,True,False),('rank47 static nested',B,False,True),('rank47 temporal nested',B,True,True)]:
        errs=[]; fold_r=[]
        for train,test in folds:
            k,r=tune(bb,train,temp) if nested else (1 if temp else None,.1)
            K=ker(bb,k); lam=r*np.mean(np.diag(bb)[train]); beta=np.linalg.solve(K[np.ix_(train,train)]+lam*np.eye(len(train)),y[train]); err=np.clip(K[np.ix_(test,train)]@beta,0,1)-y[test]
            errs.extend(err); fold_r.append(rmse(err))
        controls[name][label]={'pooled_rmse':float(rmse(np.array(errs))),'mean_fold_rmse':float(np.mean(fold_r))}
    if name=='leave coordinate-epoch group out':
        for kind in ['raw ART','equivariant ART']:
            controls[name][kind]=summarize(evaluate(A,B,folds,kind))
    print('CONTROL',name,{k:round(v['pooled_rmse'],6) for k,v in controls[name].items()},flush=True)
receipt['additional_controls']=controls
assert rank==10 and (t,s)==(20,9) and ntests==5808 and max_pred<1e-10 and max_ker_res<1e-10
pathlib.Path(__file__).with_name('temporal_results.json').write_text(json.dumps(receipt,indent=2))
