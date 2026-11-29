import numpy as np
from fractions import Fraction
from collections import Counter
import sys,re
from pathlib import Path
def mul(a,b):
    p=0
    while b:
        if b&1:p^=a
        a=((a<<1)^(0x11b if a&128 else 0))&255;b>>=1
    return p
def sbox(x):
    b=1
    for _ in range(254):b=mul(b,x)
    y=99
    for i in range(5):y^=((b<<i)|(b>>(8-i)))&255
    return y
s=np.array([sbox(x) for x in range(256)])
assert len(set(s))==256 and s[0]==99 and s[0x53]==0xed
z=np.arange(65536); graph=(z>>8)==s[z&255]
perm=z^(s[z&255]<<8)
assert np.array_equal(perm[perm],z)
psi=np.zeros(65536,complex);psi[:256]=1/16
out=psi[perm];assert np.array_equal(out!=0,graph)
print('16-qubit reversible XOR oracle: norm',np.linalg.norm(out),'graph probability',np.sum(abs(out[graph])**2))
if len(sys.argv)>1:
    q=Path(sys.argv[1]).read_text(); h=np.zeros(65536,dtype=int)
    gates=re.findall(r'gate\s+parity(\d+)\s+[^\{]*\{(.*?)\}',q,re.S);assert len(gates)==39
    for _,body in gates:
        v=np.full(65536,int(('global phase -1 omitted' in body) or bool(re.search(r'\bgphase\s*\(\s*pi\s*\)\s*;',body))),dtype=int)
        for _,a,b in re.findall(r'\b(cz|z)\s+([xy][0-7])(?:,([xy][0-7]))?;',body):
            mask=1<<(int(a[1])+8*(a[0]=='y'))
            if b:mask|=1<<(int(b[1])+8*(b[0]=='y'))
            v^=(z&mask)==mask
        h+=v
    assert np.array_equal(h==0,graph)
    print('QASM spectrum',sorted(Counter(h).items()))
else:
    # Previously enumerated spectrum, not an independent QASM check.
    counts=[256,0,0,0,0,0,0,3,22,47,135,306,588,1064,1893,3044,4613,5974,7270,8178,8096,7422,5940,4312,2926,1760,940,438,192,84,21,7,3,1,1]
    h=np.empty(65536,int);h[graph]=0;h[~graph]=np.repeat(np.arange(1,35),counts[1:]);print('Using archived spectrum in a reordered complementary basis')
assert h[h>0].min()==7 and h.max()==34
u=np.exp(-1j*.7*h);print('unitarity residual',max(abs(abs(u)**2-1)),'kernel evolution residual',np.linalg.norm(u*out-out))
g=1-2*h/41
for n in [34,50,67,83]:print(n,max(abs(g[~graph])**n),float(Fraction(27,41)**n))
