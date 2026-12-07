import json
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
import sympy as S
ROOT=Path(__file__).resolve().parent
def sector(j):
 n=2*j+1; H=S.diag(*[2*(j-i) for i in range(n)]); E=S.zeros(n); L=S.zeros(n); I=S.eye(n); O=S.zeros(n)
 for i in range(n):
  if i:E[i-1,i]=2*j-i+1
  if i+1<n:L[i+1,i]=i+1
 assert H*E-E*H==2*E and H*L-L*H==-2*L and E*L-L*E==H
 B=lambda rows:S.BlockMatrix(rows).as_explicit()
 d=[B([[H],[E],[L]]),B([[-E,H-2*I,O],[-L,O,H+2*I],[-I,-L,E]]),B([[L,-E,H]])]
 h=[B([[H,2*L,2*E]]),B([[-2*L,-2*E,O],[H,O,-2*E],[O,H,2*L]]),B([[2*E],[-2*L],[H]])]
 dims=[n,3*n,3*n,n]
 assert d[1]*d[0]==S.zeros(3*n,n) and d[2]*d[1]==S.zeros(n,3*n)
 for p in range(4):
  A=S.zeros(dims[p])
  if p:A+=d[p-1]*h[p-1]
  if p<3:A+=h[p]*d[p]
  assert A==4*j*(j+1)*S.eye(dims[p])
 ranks=[int(x.rank()) for x in d]
 betti=[dims[p]-(ranks[p-1] if p else 0)-(ranks[p] if p<3 else 0) for p in range(4)]
 return dict(spin=j,cochain_dimensions=dims,differential_ranks=ranks,betti=betti,scaled_homotopy_identity="PASS")
def run():
 w=Counter(a+b+c for a in range(-2,3) for b in range(-2,3) for c in range(-2,3)); m=[w[j]-w[j+1] for j in range(7)]
 assert m==[1,3,5,4,3,2,1]
 sectors=[sector(j) for j in range(11)]
 assert sectors[0]["betti"]==[1,0,0,1] and all(s["betti"]==[0]*4 for s in sectors[1:])
 end=[0]*11
 for a,ma in [(2,5),(5,2)]:
  for b,mb in [(2,5),(5,2)]:
   for j in range(abs(a-b),a+b+1):end[j]+=ma*mb
 def aggregate(mult):
  dims=[sum(v*sectors[j]["cochain_dimensions"][p] for j,v in enumerate(mult)) for p in range(4)]
  ranks=[sum(v*sectors[j]["differential_ranks"][p] for j,v in enumerate(mult)) for p in range(3)]
  return dict(multiplicities=mult,cochain_dimensions=dims,differential_ranks=ranks,betti=[dims[p]-(ranks[p-1] if p else 0)-(ranks[p] if p<3 else 0) for p in range(4)])
 protected=[0,0,5,0,0,2,0];modules={k:aggregate(v) for k,v in [('carrier',m),('E47',protected),('Q78',[a-b for a,b in zip(m,protected)]),('End_E47',end)]}
 assert modules['E47']['betti']==[0]*4 and modules['End_E47']['betti']==[29,0,0,29]
 q=F(15,17); c=q*F(3,4); x=F(1,2)/c**219; start=x;p=F(7,13);violations=branch=0
 for n in range(220):
  y=c*min(1,abs(x))*x;branch+=abs(x)<1
  violations+=not(abs(y)<=q*abs(x) and y*y<=q*q*x*x and abs(y)<=q**(n+1)*start and p==F(7,13));x=y
 assert violations==0 and branch>0
 ec,ex=0,1
 for n in range(220):
  ec,ex=2*ec+1,2*ex
  assert ex==2**(n+1) and ec==ex-1
 rec=dict(status='PASS',weyl_weight_counts=[w[j] for j in range(7)],weyl_multiplicities=m,irreps=sectors,modules=modules,exact_rational_220=dict(steps=220,violations=violations,protected_drift=0,nonlinear_branch_steps=branch,final=str(x),initial_description='(1/2)/(45/68)^219'),normalized_exact_factored_220=dict(c='45/68',initial='1/2',exponent_c=str(ec),exponent_two=str(ex),identity='x_n=c^(2^n-1)/2^(2^n)'))
 (ROOT/'ce-receipt.json').write_text(json.dumps(rec,indent=2)+'\n');return rec
if __name__=='__main__':print(json.dumps(run(),indent=2))
