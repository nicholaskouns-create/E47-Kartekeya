"""All-atom version: Hessian spectrum of a real force field at a relaxed structure.

  python3 all_atom_spread.py FILE.pdb:CHAIN:FIRST-LAST ...     (needs openmm, numpy)
  published runs: pdb1ubi.pdb:A:1-17  pdb1ubi.pdb:A:23-34  pdb1ejg.pdb:A:1-46

amber14 with GBn2 implicit solvent, no cutoff, L-BFGS minimisation, central differences of the forces.
"""
import io, json, sys, time
import numpy as np
import openmm as mm, openmm.app as app, openmm.unit as u
JOBS=[]
for a_ in sys.argv[1:]:
    f_,c_,r_=a_.rsplit(':',2); JOBS.append((a_.split('/')[-1],f_,c_,*map(int,r_.split('-'))))
def cut(f,c,a,b):
    seen={};L=[]
    for l in open(f):
        if l.startswith('ENDMDL'): break
        if l[:4]!='ATOM' or l[21]!=c or not a<=int(l[22:26])<=b: continue
        el=l[76:78].strip() or l[12:16].strip().lstrip('0123456789')[0]
        if el in('H','D') : continue
        k=(l[22:27],l[12:16]); 
        if k in seen: continue
        r=int(l[22:26])
        if seen.setdefault(('res',r),l[17:20])!=l[17:20]: continue
        seen[k]=1; L.append(l[:16]+' '+l[17:])
    return io.StringIO(''.join(L)+'TER\nEND\n')
ff=app.ForceField('amber14-all.xml','implicit/gbn2.xml'); out=[]
def cg(w,tol,rng,n=20):   # worst over random right-hand sides, relative error norm, full reorthogonalisation not needed at these depths
    best=0
    for _ in range(n):
        b=rng.normal(size=len(w)); x=np.zeros(len(w)); r=b-w*x; p=r.copy(); xs=b/w; k=0; e0=np.sqrt((w*xs*xs).sum())
        while np.sqrt((w*(x-xs)**2).sum())>tol*e0 and k<20*len(w):
            Ap=w*p; a=(r@r)/(p@Ap); x+=a*p; rn=r-a*Ap; p=rn+(rn@rn)/(r@r)*p; r=rn; k+=1
        best=max(best,k)
    return best
for name,f,c,a,b in JOBS:
    t=time.time(); pdb=app.PDBFile(cut(f,c,a,b)); M=app.Modeller(pdb.topology,pdb.positions)
    try:
        if True:   # free C-terminus of a cut chain
            last=list(M.topology.residues())[-1]; at={x.name:x.index for x in last.atoms()}
            if 'OXT' not in at:
                P=np.array(M.positions.value_in_unit(u.nanometer)); O,C,CA=P[at['O']],P[at['C']],P[at['CA']]; v=-((O-C)/np.linalg.norm(O-C)+(CA-C)/np.linalg.norm(CA-C)); q=C+.125*v/np.linalg.norm(v)
                s=io.StringIO(); app.PDBFile.writeFile(M.topology,M.positions,s,keepIds=True); L=s.getvalue().split('\n'); i=max(i for i,l in enumerate(L) if l.startswith('ATOM')); l=L[i]; L.insert(i+1,l[:12]+' OXT'+l[16:30]+''.join('%8.3f'%(10*z) for z in q)+l[54:76]+' O'); pdb=app.PDBFile(io.StringIO('\n'.join(L))); M=app.Modeller(pdb.topology,pdb.positions)
        M.addHydrogens(ff,pH=7.0); S=ff.createSystem(M.topology,nonbondedMethod=app.NoCutoff)
    except Exception as e: print(name,'skipped:',str(e)[:160]); continue
    ctx=mm.Context(S,mm.VerletIntegrator(.001),mm.Platform.getPlatformByName('Reference')); ctx.setPositions(M.positions)
    mm.LocalEnergyMinimizer.minimize(ctx,1e-4,0); n=S.getNumParticles()
    F=lambda x:(ctx.setPositions(x.reshape(-1,3)),ctx.getState(getForces=True).getForces(asNumpy=True).value_in_unit(u.kilojoule_per_mole/u.nanometer).ravel().copy())[1]
    x=ctx.getState(getPositions=True).getPositions(asNumpy=True).value_in_unit(u.nanometer).ravel().copy(); g=np.abs(F(x)).max()
    h=1e-5; H=np.zeros((3*n,3*n))
    for i in range(3*n):
        x[i]+=h; fp=F(x); x[i]-=2*h; fm=F(x); x[i]+=h; H[i]=-(fp-fm)/(2*h)
    asym=np.abs(H-H.T).max()/np.abs(H).max(); H=(H+H.T)/2; w=np.sort(np.linalg.eigvalsh(H));
    neg=int((w<-1).sum()); o=np.argsort(abs(w)); ze=w[o[:6]]; p=np.sort(w[o[6:]]); R=p[-1]/p[0]; r=1+int((np.diff(p)>1e-9*p[-1]).sum()); rng=np.random.default_rng(47)
    q=(R-1)/(R+1); d=dict(name=name,residues=len(list(M.topology.residues())),atoms=n,dim=3*n,maxforce=g,asym=asym,negative=neg,zeros=ze.tolist(),lmin=p[0],lmax=p[-1],R=R,r=r,positive=len(p),fixed=int(np.ceil(np.log(1e6)/-np.log1p(-2/(R+1)))),cheb=int(np.ceil(np.arccosh(1e6)/np.arccosh((R+1)/(R-1)))),cg=cg(p,1e-6,rng))
    lg=np.histogram(np.log10(p),bins=np.arange(-1,8))[0].tolist() if p[0]>0 else None; d['decades']=lg; out.append(d); print(json.dumps({k:(round(v,6) if isinstance(v,float) else v) for k,v in d.items() if k!='zeros'}),'zeros',np.round(ze,3),round(time.time()-t),'s',flush=True)
