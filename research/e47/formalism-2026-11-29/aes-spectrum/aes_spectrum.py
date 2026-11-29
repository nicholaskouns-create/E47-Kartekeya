import numpy as np
from pathlib import Path
from fractions import Fraction
from collections import Counter
import json
from itertools import combinations
base=Path(__file__).parent
names=[f'{a}{i}' for a in 'xy' for i in range(8)]
qs=[[sum(1<<names.index(v) for v in t.split('*')) if t!='1' else 0 for t in l.split(' =')[0].split(' + ')] for l in (base/'aes_sbox_mq.txt').read_text().splitlines()]
z=np.arange(65536,dtype=np.uint32)
E=np.zeros(len(z),dtype=np.int32)
psi=np.ones(len(z),complex)/256
qasm=['OPENQASM 2.0;','include "qelib1.inc";','qreg q[16];']
for terms in qs:
    r=np.zeros(len(z),dtype=bool)
    for m in terms:r^=(z&m)==m
    E+=r
    # Simulate phase oracle gate by gate on a full statevector.
    out=psi.copy()
    for m in terms:
        bits=[i for i in range(16) if m>>i&1]
        out[(z&m)==m]*=-1
        if len(bits)==1:qasm.append(f'z q[{bits[0]}];')
        elif len(bits)==2:qasm.append(f'cz q[{bits[0]}],q[{bits[1]}];')
        else:qasm.append('// global phase -1 (irrelevant for uncontrolled oracle)')
    assert np.array_equal(out,psi*(1-2*r.astype(int)))
    # Separate circuit per parity oracle, not their product.
    (base/f'aes_oracle_{len([p for p in []])}.unused') if False else None
# write separate gate definitions, usable individually
qasm=['OPENQASM 2.0;','include "qelib1.inc";']
for k,terms in enumerate(qs):
    qasm.append(f'gate parity{k+1} '+','.join(names)+' {')
    for m in terms:
        b=[names[i] for i in range(16) if m>>i&1]
        if len(b)==1:qasm.append(f' z {b[0]};')
        elif len(b)==2:qasm.append(f' cz {b[0]},{b[1]};')
        else:qasm.append(' // global phase -1 omitted')
    qasm.append('}')
qasm+=['qreg q[16];','// Example: apply first parity oracle','parity1 '+','.join(f'q[{i}]' for i in range(16))+';']
(base/'aes_parity.qasm').write_text('\n'.join(qasm)+'\n')
c=Counter(map(int,E)); d=min(k for k in c if k); L=max(c); roots=sorted(k for k in c if k)
p=np.ones(len(z));
for k in roots:p*=1-E/k
assert np.max(abs(p-(E==0)))<1e-8
print(dict(equations=len(qs),spectrum=sorted(c.items()),gap=d,max=L,eps=str(Fraction(2,L+d)),ratio=str(Fraction(L-d,L+d)),degree=len(roots),projector_error=float(np.max(abs(p-(E==0))))))
for n in [10,20,50,100,200]:
    t=np.polynomial.chebyshev.chebval((L+d-2*E)/(L-d),[0]*n+[1])/np.cosh(n*np.arccosh((L+d)/(L-d)))
    print(n, max(abs(t[E>0])),1/np.cosh(n*np.arccosh((L+d)/(L-d))),float(Fraction(L-d,L+d))**n)
