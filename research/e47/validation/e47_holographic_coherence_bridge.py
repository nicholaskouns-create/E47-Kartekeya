#!/usr/bin/env python3
"""E47 spectral–spherical bridge: reuses the canonical crystal geometry engine."""
import sys, math, json
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"plates"))
from e47_crystal_geometry import build, metrics, band
N,P,faces,edges=build()
M=metrics(N,P,faces,edges); b=band(N,P,faces,edges)
assert (M["V"],M["E"],M["F"],M["chi"])==(90,135,47,2)
assert M["census"]=={4:3,5:14,6:23,7:6,8:1}
assert b["F"]==19
R=P/np.linalg.norm(P,axis=1)[:,None]
def tri(a,b,c):
    return 2*math.atan2(abs(np.linalg.det(np.array([a,b,c]))),
                        1+a@b+b@c+c@a)
areas=[]
for ids in faces:
    v=R[ids]; ctr=v.mean(axis=0); ctr/=np.linalg.norm(ctr)
    areas.append(sum(tri(ctr,a,q) for a,q in zip(v,np.roll(v,-1,axis=0))))
area=sum(areas)
assert abs(area-4*math.pi)<1e-10
spec=[(0,1),(2,9),(6,25),(12,28),(20,27),(30,22),(42,13)]
C=np.concatenate([np.repeat(c,n) for c,n in spec])
K=(C-6)*(C-30); B=K*K; mask=K==0
assert len(K)==125 and int(mask.sum())==47
gamma=1-B/99144
rho=max(abs(gamma[~mask]))
assert abs(rho-15/17)<1e-14
rng=np.random.default_rng(47); x=rng.normal(size=125); x/=np.linalg.norm(x)
a=float(np.linalg.norm(x[mask])**2); q=float(np.linalg.norm(x[~mask])**2)
occ=lambda t:a/(a+q*math.exp(-2*t))
assert abs(occ(12)-1)<1e-9 and abs(a+q-1)<1e-13
print(json.dumps({"V":M["V"],"E":M["E"],"F":M["F"],"chi":M["chi"],
 "band_facets":b["F"],"spherical_area":area,
 "area_residual":abs(area-4*math.pi),"rank":int(mask.sum()),
 "carrier":len(K),"rank_fraction":47/125,
 "gamma_complement_norm":float(rho),
 "occupancy_t0":occ(0),"occupancy_t12":occ(12),
 "scope":"finite geometric boundary and spectral contraction only"},indent=2))
