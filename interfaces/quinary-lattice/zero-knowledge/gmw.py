"""Generic GMW/Watrous NP proof compiler for modular paired-bit relations.
Reference only: SHAKE as a candidate qPRG, honest independent CRS required.
Full E47 graph compilation is polynomial but can be very large.
"""
import math, secrets, json
from e47_zk import Naor, q

class Circuit:
    def __init__(self): self.values={}; self.clauses=[]; self.count=0; self.false=self.var(0); self.clauses.append((-self.false,)); self.true=self.var(1); self.clauses.append((self.true,))
    def var(self,v): self.count+=1; self.values[self.count]=int(v);return self.count
    def val(self,a):return self.values[abs(a)]^(a<0)
    def gate(self,a,b,op):
        t=self.var(op(self.val(a),self.val(b)))
        for x in (0,1):
            for y in (0,1):self.clauses.append(((-a if x else a),(-b if y else b),(t if op(x,y) else -t)))
        return t
    def AND(self,a,b):return self.gate(a,b,lambda x,y:x&y)
    def OR(self,a,b):return self.gate(a,b,lambda x,y:x|y)
    def XOR(self,a,b):return self.gate(a,b,lambda x,y:x^y)
    def const(self,n,L):return [self.true if n>>i&1 else self.false for i in range(L)]
    def add(self,a,b):
        c=self.false;out=[]
        for x,y in zip(a,b):
            t=self.XOR(x,y);out.append(self.XOR(t,c));c=self.OR(self.AND(x,y),self.AND(t,c))
        return out,c
    def mux(self,s,a,b):return self.OR(self.AND(s,a),self.AND(-s,b))
    def modadd(self,a,b,mod):
        L=len(a);v,carry=self.add(a,b);assert self.val(carry)==0
        d,ge=self.add(v,self.const((1<<L)-mod,L));return [self.mux(ge,x,y) for x,y in zip(d,v)]
    def force(self,a):self.clauses.append((a,))

def compile_relation(M,t,w=None,mod=q):
    known=w is not None
    if not known:w=[0]*len(M[0])
    C=Circuit();bits=[C.var(v) for v in w];L=(2*mod-2).bit_length()
    for j in range(0,len(bits),2):C.force(C.XOR(bits[j],bits[j+1]))
    for row,target in zip(M,t):
        acc=C.const(0,L)
        for b,c in zip(bits,row):
            c=int(c)%mod
            if c:acc=C.modadd(acc,[b if c>>i&1 else C.false for i in range(L)],mod)
        for j,a in enumerate(acc):C.force(a if int(target)>>j&1 else -a)
    if known:assert all(any(C.val(a) for a in clause) for clause in C.clauses)
    return C

def graph(C,known=True):
    colors=[0,1,2]; edges={(0,1),(0,2),(1,2)}
    def vertex(col):colors.append(col);return len(colors)-1
    def edge(a,b):assert a!=b;edges.add(tuple(sorted((a,b))))
    lit={}
    for i in range(1,C.count+1):
        a=vertex(0 if C.values[i] else 1);b=vertex(1 if C.values[i] else 0);lit[i]=a;lit[-i]=b;edge(a,b);edge(a,2);edge(b,2)
    def nae(v):
        cs=[colors[i] for i in v]
        if known:assert len(set(cs))>1
        import itertools
        perm=next((p for p in itertools.permutations(range(3)) if all(a!=b for a,b in zip(p,cs))),(0,1,2))
        a,b,c=[vertex(x) for x in perm];edge(a,b);edge(a,c);edge(b,c)
        for u,x in zip([a,b,c],v):edge(u,x)
    for cl in C.clauses:
        cl=list(cl)+[cl[-1]]*(3-len(cl));a,b,c=[lit[i] for i in cl]
        t=next((t for t in (0,1) if len({colors[a],colors[b],t})>1 and len({1-t,colors[c],1})>1),0)
        h=vertex(t);nh=vertex(1-t);edge(h,nh);edge(h,2);edge(nh,2);nae([a,b,h]);nae([nh,c,1])
    edges=sorted(edges)
    if known:assert all(colors[a]!=colors[b] for a,b in edges)
    return colors,edges

def first(colors,com):
    p=[0,1,2];secrets.SystemRandom().shuffle(p);values=[p[c] for c in colors]
    C,R=zip(*(com.commit(bytes([c])) for c in values));return C,(values,R)
def open_edge(state,e):
    v,r=state;return [(v[i],r[i]) for i in e]
def verify(C,e,response,com):
    if len(response)!=2:return False
    return response[0][0]!=response[1][0] and all(c in (0,1,2) and com.verify(C[i],bytes([c]),r) for i,(c,r) in zip(e,response))
def simulated(num,e,com):
    a,b=secrets.SystemRandom().sample(range(3),2);v=[0]*num;v[e[0]]=a;v[e[1]]=b
    C,R=zip(*(com.commit(bytes([c])) for c in v));return C,open_edge((v,R),e)
def run():
    M=[[q-1,0,3,0],[1,0,2,0]];w=[1,0,1,0];t=[2,3]
    C=compile_relation(M,t,w);colors,edges=graph(C);com=Naor();
    pub=compile_relation(M,t);_,pubedges=graph(pub,known=False);assert pub.clauses==C.clauses and pubedges==edges
    commits,st=first(colors,com);e=secrets.choice(edges);response=open_edge(st,e);assert verify(commits,e,response,com)
    assert not verify(commits,e,[(response[1][0],response[0][1]),response[1]],com)
    commits,response=simulated(len(colors),e,com);assert verify(commits,e,response,com)
    out={'q':q,'test_relation_rows':2,'test_paired_witness_length':4,'boolean_variables':C.count,'clauses':len(C.clauses),'graph_vertices':len(colors),'graph_edges':len(edges),'public_graph_matches_witness_graph':True,'honest_naor_edge_opening':True,'tamper_rejected':True,'witness_free_edge_simulation':True,'sequential_rounds_for_128_bit_edge_term':math.ceil(128*math.log(2)/-math.log1p(-1/len(edges))),'scope':'small relation over actual q; full E47 Stern separately executed; GMW full E47 graph not compiled; no adversarial quantum simulation or security certification'}
    print(json.dumps(out,indent=2))
if __name__=='__main__':run()
