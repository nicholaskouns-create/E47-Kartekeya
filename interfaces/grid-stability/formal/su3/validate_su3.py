import sympy as s
import json
from pathlib import Path
H=s.diag(2,0,-2); E=s.Matrix([[0,2,0],[0,0,1],[0,0,0]]); F=s.Matrix([[0,0,0],[1,0,0],[0,2,0]])
comm=lambda a,b:a*b-b*a
assert comm(H,E)==2*E and comm(H,F)==-2*F and comm(E,F)==H
v=s.zeros(3); v[0,2]=1
B=[]
for k in range(5):
 B.append(v); v=comm(F,v)/(k+1)
assert v==s.zeros(3)
for j,v in enumerate(B):
 assert comm(H,v)==(4-2*j)*v
 assert comm(E,v)==((5-j)*B[j-1] if j else s.zeros(3))
 assert comm(F,v)==((j+1)*B[j+1] if j<4 else s.zeros(3))
T=s.Matrix.hstack(*[a.reshape(9,1) for a in [H,E,F]+B]); assert T.rank()==8
assert all(s.trace(a)==0 for a in [H,E,F]+B)
R=[s.Matrix(3,3,a) for a in [[0,0,0,0,0,-1,0,1,0],[0,0,1,0,0,0,-1,0,0],[0,-1,0,1,0,0,0,0,0]]]
S=[s.Matrix(3,3,a) for a in [[0,1,0,1,0,0,0,0,0],[0,0,1,0,0,0,1,0,0],[0,0,0,0,0,1,0,1,0],[1,0,0,0,-1,0,0,0,0],[1,0,0,0,1,0,0,0,-2]]]
assert all(comm(R[i],R[(i+1)%3])==R[(i+2)%3] for i in range(3))
assert [-sum((comm(r,comm(r,a)) for r in R),s.zeros(3)) for a in R+S]==[2*a for a in R]+[6*a for a in S]
assert all(comm(a,b).T==comm(a,b) for a in R for b in S)
assert all(comm(a,b).T==-comm(a,b) for a in S for b in S)
A=s.diag(*range(4,-5,-2)); U=s.zeros(5); D=s.zeros(5)
for i in range(5):
 if i: U[i-1,i]=5-i
 if i<4: D[i+1,i]=i+1
I=s.eye(5)
def total(a): return sum((s.kronecker_product(*[a if j==k else I for j in range(3)]) for k in range(3)),s.zeros(125))
Jz=total(A)/2; Jp=total(U); Jm=total(D); C=Jz*(Jz+s.eye(125))+Jm*Jp
nodes=[0,2,6,12,20,30,42]
blocks=[[i for i in range(125) if i//25+i//5%5+i%5==w] for w in range(13)]
dims=[sum(len(b)-(C.extract(b,b)-l*s.eye(len(b))).rank() for b in blocks) for l in nodes]
assert dims==[1,9,25,28,27,22,13]
K=(C-6*s.eye(125))*(C-30*s.eye(125))
assert sum(K.extract(b,b).rank() for b in blocks)==78
ks=[(l-6)**2*(l-30)**2 for l in nodes if l not in (6,30)]
assert min(ks)==11664 and max(ks)==186624 and max(abs(1-s.Rational(k,99144)) for k in ks)==s.Rational(15,17)
receipt=dict(status='PASS',basis_rank=8,adjoint_casimir=[2]*3+[6]*5,tensor_dimension=125,casimir_nodes=nodes,multiplicities=dims,kernel_rank=47,selector_rank=78,q='15/17',gap=11664,top=186624,scope='Exact matrix and spectral census; principal SO(3) image, not full SU(3) invariance.')
Path(__file__).with_name('python-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
