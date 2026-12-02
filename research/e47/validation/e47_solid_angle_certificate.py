#!/usr/bin/env python3
"""E47 facet solid-angle and six-qubit statevector certificate.
Requires numpy scipy sympy; imports existing canonical e47_crystal_geometry.py.
No gate-level hardware claim. Label-to-normal construction is a convention.
"""
from pathlib import Path
import sys, math, csv, json
import numpy as np
from sympy.physics.wigner import clebsch_gordan
here=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(here/'plates'))
from e47_crystal_geometry import build, band, LABELS
N,V,faces,edges=build()
assert (len(V),len(edges),len(faces))==(90,135,47)
assert band(N,V,faces,edges)['F']==19
assert sum(abs(n[2])<1e-14 for n in N)==7
S=V/np.linalg.norm(V,axis=1)[:,None]
def triangle(a,b,c):
    return 2*math.atan2(abs(np.linalg.det(np.array([a,b,c]))),1+a@b+b@c+c@a)
def area(f):
    q=S[f]; center=q.mean(axis=0);center/=np.linalg.norm(center)
    return sum(triangle(center,p,q) for p,q in zip(q,np.roll(q,-1,axis=0)))
A=np.array([area(f) for f in faces]); p=A/(4*math.pi)
assert abs(A.sum()-4*math.pi)<1e-11
entropy=float(-p@np.log(p)); neff=math.exp(entropy); kl=math.log(47)-entropy
M=(2,1,0,-1,-2); product=[(a,b,c) for a in M for b in M for c in M]
B=np.zeros((125,47),dtype=complex)
for col,(J,j12,m) in enumerate(LABELS):
    for i,(m1,m2,m3) in enumerate(product):
        m12=m1+m2
        if abs(m12)<=j12 and m12+m3==m:
            B[i,col]=complex(clebsch_gordan(2,2,j12,m1,m2,m12)*clebsch_gordan(j12,2,J,m12,m3,m))
assert np.linalg.norm(B.conj().T@B-np.eye(47))<1e-12
rng=np.random.default_rng(4725); alpha=rng.normal(size=47)+1j*rng.normal(size=47);alpha/=np.linalg.norm(alpha)
psi=np.zeros(64,dtype=complex);psi[:47]=alpha
e0=np.eye(64,dtype=complex)[:,0]; phase=psi[0]/abs(psi[0]); u=e0-psi/phase
U=phase*(np.eye(64)-2*np.outer(u,u.conj())/np.vdot(u,u))
prep=U@e0; fidelity=float(abs(np.vdot(psi,prep))**2)
roundtrip=float(np.linalg.norm(B@prep[:47]-B@alpha))
assert abs(fidelity-1)<1e-12 and roundtrip<1e-12
assert np.linalg.norm(U.conj().T@U-np.eye(64))<1e-12
assert abs(np.dot(np.abs(alpha)**2/A,A)-1)<1e-12
out=Path(__file__).resolve().parent
with (out/'e47_47facet_solid_angles.csv').open('w',newline='') as file:
    writer=csv.writer(file);writer.writerow(['facet','J','j12','m','solid_angle_sr','sphere_fraction'])
    for i,((J,j,m),aa,pp) in enumerate(zip(LABELS,A,p),1):writer.writerow([f'F{i:02}',J,j,m,f'{aa:.16g}',f'{pp:.16g}'])
result={'facets':47,'vertices':90,'edges':135,'equator_facets':19,'equator_normals':7,
 'total_solid_angle':float(A.sum()),'absolute_residual_4pi':float(abs(A.sum()-4*math.pi)),
 'entropy_nats':entropy,'effective_facets':neff,'KL_vs_uniform_nats':kl,
 'sector_solid_angles':{str(J):float(sum(a for (j,_,_),a in zip(LABELS,A) if j==J)) for J in (2,5)},
 'statevector_qubits':6,'statevector_fidelity':fidelity,'roundtrip_error':roundtrip,
 'evidence':'Classical statevector, no gate compilation or physical hardware'}
(out/'e47_spherical_information_result.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
