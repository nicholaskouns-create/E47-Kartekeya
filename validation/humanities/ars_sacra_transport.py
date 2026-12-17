"""Exact finite transport identities and illustrative textual predicates."""
from itertools import product
from fractions import Fraction as Q
def mm(a,b):
    return tuple(tuple(sum(x*y for x,y in zip(r,c)) for c in zip(*b)) for r in a)
def tr(a): return tuple(zip(*a))
def eye(n): return tuple(tuple(int(i==j) for j in range(n)) for i in range(n))
# Three semantic states embedded into four media, using different signed basis injections.
F=[]
for n,positions,signs in [(4,(0,1,3),(1,1,1)),(5,(3,0,4),(1,-1,1)),(6,(5,2,0),(-1,1,1)),(8,(7,4,1),(1,1,-1))]:
    F.append(tuple(tuple(signs[j] if i==positions[j] else 0 for j in range(3)) for i in range(n)))
D=[tr(f) for f in F]
T=lambda i,j:mm(F[j],D[i])
for i in range(4):
    assert mm(D[i],F[i])==eye(3)
    p=T(i,i)
    assert mm(p,p)==p==tr(p)
for i,j,k in product(range(4),repeat=3):
    assert mm(T(j,k),T(i,j))==T(i,k)
states=list(product((0,1),repeat=3))
lev=[h*c for h,c,l in states]
hul=[l for h,c,l in states]
diag=lambda v:tuple(tuple(v[i] if i==j else 0 for j in range(len(v))) for i in range(len(v)))
P,R=diag(lev),diag(hul)
assert mm(P,P)==P and mm(R,R)==R and mm(P,R)==mm(R,P)
assert sum(lev)==2 and sum(hul)==4 and sum(a*b for a,b in zip(lev,hul))==1
print("PASS: 64 transport compositions, 4 orthogonal projectors, 8 predicate states; ranks 2, 4, intersection 1.")
print("Synthetic encoders, not measured historical fidelity or comprehensive halakhah.")
