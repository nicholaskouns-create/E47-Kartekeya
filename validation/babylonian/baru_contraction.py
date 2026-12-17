"""Exact finite synthetic consistency contraction; no historical prediction data."""
from fractions import Fraction as F
from math import sqrt

def mv(A, x):
    return tuple(sum(a*b for a,b in zip(row,x)) for row in A)

def mm(A,B):
    return tuple(tuple(sum(a*b for a,b in zip(row,col)) for col in zip(*B)) for row in A)

I=tuple(tuple(F(i==j) for j in range(4)) for i in range(4))
B=((F(1),F(-1),F(0),F(0)),(F(0),F(0),F(1),F(-1)))
K=mm(tuple(zip(*B)),B)
G=tuple(tuple(I[i][j]-K[i][j]/4 for j in range(4)) for i in range(4))
P=tuple(tuple(I[i][j]-K[i][j]/2 for j in range(4)) for i in range(4))
assert mm(K,K)==tuple(tuple(2*x for x in row) for row in K)
assert mm(P,P)==P and tuple(zip(*P))==P
assert mm(B,P)==((0,0,0,0),(0,0,0,0))
assert mm(G,P)==P and sum(P[i][i] for i in range(4))==2
z=(F(1,2),F(1,10),F(1,10),F(3,10))
target=mv(P,z)
assert target==(F(3,10),F(3,10),F(1,5),F(1,5))
r0=mv(B,z)
for n in range(41):
    assert mv(B,z)==tuple(r/2**n for r in r0)
    assert mv(P,z)==target
    assert sum(z)==1 and min(z)>=0
    if n in (0,5,10,20,40):
        print(n, format(sqrt(float(sum(x*x for x in mv(B,z)))),'.12g'))
    if n<40:
        z=mv(G,z)
print("PASS: exact projector, rank 2, preserved target, contraction 1/2")
