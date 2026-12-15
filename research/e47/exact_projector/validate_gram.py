"""Exact E47 Gram-metric certificate. Requires SymPy; no floating point."""
import itertools, json, math
from pathlib import Path
from sympy import Matrix, eye, zeros, diag, Rational, factorint

labels = list(itertools.product(range(5), repeat=3))
index = {d:i for i,d in enumerate(labels)}
weights = [math.prod(math.comb(4,x) for x in d) for d in labels]
blocks = []
for m in range(-6,7):
    ids = [i for i,d in enumerate(labels) if 6-sum(d)==m]
    ix = {labels[i]:j for j,i in enumerate(ids)}
    n = len(ids)
    C = m*(m+1)*eye(n)
    for j,i in enumerate(ids):
        d = labels[i]
        for a in range(3):
            if d[a]==0: continue
            u = list(d); u[a]-=1
            for b in range(3):
                if u[b]==4: continue
                v = u.copy(); v[b]+=1
                C[ix[tuple(v)],j] += d[a]*(4-u[b])
    I = eye(n); N=I
    for c in (0,2,12,20,31,42): N=N*(C-c*I)
    P=N/1814400
    K=(C-6*I)*(C-30*I)
    W=diag(*[Rational(1,weights[i]) for i in ids])
    assert P*P==P and K*P==zeros(n) and P.T*W==W*P
    assert P+K*(-C**4+71*C**3-1352*C**2+5488*C+10080*I)/1814400==I
    piv=P.rref()[1]
    B=P[:,list(piv)]
    G=B.T*W*B
    assert B*G.inv()*B.T*W==P if piv else P==zeros(n)
    blocks.append(dict(weight=m,rank=len(piv),pivots=[ids[j] for j in piv],gram_det=str(G.det())))
det=math.prod(Rational(r['gram_det']) for r in blocks)
fac={int(k):int(v) for k,v in factorint(int(det.p)).items()}
for k,v in factorint(int(det.q)).items():fac[int(k)]=fac.get(int(k),0)-int(v)
fac={k:v for k,v in sorted(fac.items()) if v}
square_class=math.prod(k for k,v in fac.items() if v%2)
assert sum(r['rank'] for r in blocks)==47
assert square_class==42
result=dict(field='Q(sqrt(6))',basis='pivot columns of rational projector P_prime, lifted by D=diag(1/sqrt(binomial product))',rank=47,blocks=blocks,gram_det=str(det),factorization=fac,rational_square_class=square_class,gram_projector_identity=True,orthonormal_basis_over_Qsqrt6=False,required_extension_contains_sqrt7=True)
print(json.dumps(result,indent=2))
Path(__file__).with_name('gram_receipt.json').write_text(json.dumps(result,indent=2)+'\n')
