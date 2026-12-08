from fractions import Fraction as F
import json
from pathlib import Path

def atan_bounds(q,n=100):
    s=sum((F((-1)**k,(2*k+1)*q**(2*k+1)) for k in range(n+1)),F(0))
    r=s+F((-1)**(n+1),(2*n+3)*q**(2*n+3))
    return min(s,r),max(s,r)

a,b=atan_bounds(5); c,d=atan_bounds(239)
lo,hi=16*a-4*d,16*b-4*c
checks=0; rows=[]; term=F(1); L=F(2); S=F(1)
for n in range(257):
    R=F(1)
    for k in range(n,0,-1): R=1+F(k,2*k+1)*R
    assert 2*R==L; checks+=1
    next_term=term*F(n+1,2*n+3); U=L+4*next_term
    assert L<lo<hi<U; checks+=1
    assert U-L<=F(2,2**n); checks+=1
    C=F(2)
    for k in range(n,1,-1): C=2+F((2*k-1)**2,C)
    B=F(4) if n==0 else 4/(1+1/C)
    assert B==4*S; checks+=1
    if n in [0,1,10,47,64,124,256]:
        rows.append(dict(n=n,numerator=str(L.numerator),denominator=str(L.denominator),width=str(U-L),width_float=float(U-L)))
    term=next_term; L+=2*term; S+=F((-1)**(n+1),2*n+3)
result=dict(assertions=checks,depths=257,method='Exact Fraction arithmetic; independent Machin alternating-series enclosure',rows=rows)
Path(__file__).with_name('receipt.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
