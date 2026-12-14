"""E47 Stern relation demonstrator. SHAKE256 PRG is a candidate assumption, not a security certification."""
import hashlib, secrets, json, math, sys, threading
import numpy as np
q=8380417; D=1814400; rng=np.random.default_rng(47) # reproducible SYNTHETIC public test fixtures only

def projector():
    I=np.eye(5,dtype=np.int64); z=np.diag(np.arange(-2,3)); jp=np.diag([4,3,2,1],-1); jm=np.diag([1,2,3,4],1)
    total=lambda a:np.kron(np.kron(a,I),I)+np.kron(np.kron(I,a),I)+np.kron(np.kron(I,I),a)
    Z=total(z); C=Z@Z+Z+total(jm)@total(jp); I=np.eye(125,dtype=np.int64); T=I.copy()
    for r in [0,2,12,20,31,42]: T=(T@(C-r*I))%q
    P=T*pow(D,-1,q)%q
    assert np.array_equal(P@P%q,P) and np.trace(P)%q==47
    return P

def canonical(a, shape):
    a=np.asarray(a)
    if a.shape!=shape or a.dtype.kind not in 'iu' or np.any(a<0) or np.any(a>=q):
        raise ValueError('noncanonical field array')
    return a.astype(np.int64,copy=False)

def mv(M,x):
    M=np.asarray(M)
    if M.ndim!=2: raise ValueError('matrix shape')
    M=canonical(M,M.shape); x=canonical(x,(M.shape[1],))
    if M.shape[1]*(q-1)**2>np.iinfo(np.int64).max:
        return np.array([sum(int(a)*int(b) for a,b in zip(row,x))%q for row in M],dtype=np.int64)
    return M@x%q
def mask(n): return np.array([secrets.randbelow(q) for _ in range(n)],dtype=np.int64)
def swaps(n): return np.array([secrets.randbits(1) for _ in range(n)],dtype=np.int64)
def perm(x,s): return x.reshape(-1,2)[np.arange(len(s))[:,None],np.stack([s,1-s],axis=1)].reshape(-1)
def enc(*a):
    return b''.join(canonical(x,np.shape(x)).astype('<u4').tobytes() for x in a)
def dec(data,count):
    if type(count) is not int or count<0 or not isinstance(data,bytes) or len(data)!=4*count:
        raise ValueError('noncanonical field length')
    return canonical(np.frombuffer(data,dtype='<u4'),(count,))
def serialization_regression():
    x=np.array([0,1,q-1],dtype=np.uint64)
    assert enc(x)==b'\x00\x00\x00\x00\x01\x00\x00\x00'+(q-1).to_bytes(4,'little')
    assert np.array_equal(dec(enc(x),3),x)
    assert enc(x[:1],x[1:])==enc(x)
    for bad in ([-1],[q],[2**32],[1.0],[True],np.array([2**64-1],dtype=np.uint64)):
        try: enc(bad)
        except ValueError: pass
        else: raise AssertionError('invalid field encoding accepted')
    for bad in (b'',b'\x00'*5,q.to_bytes(4,'little'),b'\xff'*4):
        try: dec(bad,1)
        except ValueError: pass
        else: raise AssertionError('invalid field decoding accepted')
def valid(z): return np.all((z==0)|(z==1)) and np.all(z.reshape(-1,2).sum(axis=1)==1)
def G(seed): return int.from_bytes(hashlib.shake_256(b'E47-NAOR-PRG-v1\0'+seed).digest(96),'little')
class Naor:
    def __init__(self): self.R=int.from_bytes(secrets.token_bytes(96),'little')
    def commit(self,msg):
        seeds=secrets.token_bytes(32*8*len(msg)); out=bytearray()
        for i in range(8*len(msg)):
            g=G(seeds[32*i:32*i+32]); out.extend((g^(self.R*((msg[i//8]>>(i%8))&1))).to_bytes(96,'little'))
        return bytes(out),seeds
    def verify(self,c,msg,seeds):
        if len(seeds)!=256*len(msg) or len(c)!=768*len(msg): return False
        for i in range(8*len(msg)):
            g=G(seeds[32*i:32*i+32]); v=g^(self.R*((msg[i//8]>>(i%8))&1))
            if v!=int.from_bytes(c[96*i:96*i+96],'little'): return False
        return True
class DemoHash:
    def commit(self,msg):
        r=secrets.token_bytes(32); return hashlib.shake_256(b'E47-demo\0'+r+msg).digest(64),r
    def verify(self,c,msg,r): return len(r)==32 and secrets.compare_digest(c,hashlib.shake_256(b'E47-demo\0'+r+msg).digest(64))

def first(M,w,com):
    u=mask(len(w)); s=swaps(len(w)//2); v=(u+w)%q
    payload=[enc(s,mv(M,u)),enc(perm(u,s)),enc(perm(v,s))]
    C,R=zip(*(com.commit(m) for m in payload)); return C,(u,s,v,w,R)
def respond(st,b):
    u,s,v,w,R=st
    if b==0:return (perm(u,s),perm(w,s),R[1],R[2])
    if b==1:return (s,v,R[0],R[2])
    if b==2:return (s,u,R[0],R[1])
    raise ValueError('challenge')
class SingleUseRound:
    """One response per first message. Extraction tests use respond directly."""
    def __init__(self,M,w,com):
        self.commitments,self._state=first(M,w,com)
        self._lock=threading.Lock()
    def answer(self,b):
        with self._lock:
            state,self._state=self._state,None
        if state is None: raise ValueError('round already consumed')
        return respond(state,b)

def verify(M,t,C,b,resp,com):
    try:
        return _verify(M,t,C,b,resp,com)
    except (TypeError,ValueError,OverflowError,IndexError):
        return False

def _verify(M,t,C,b,resp,com):
    if b not in (0,1,2) or len(resp)!=4 or len(C)!=3:return False
    a,z,r,h=resp; N=M.shape[1]; a=np.asarray(a); z=np.asarray(z)
    if a.ndim!=1 or z.shape!=(N,) or a.dtype.kind not in 'iu' or z.dtype.kind not in 'iu':return False
    if np.any(z<0) or np.any(z>=q):return False
    a=canonical(a,a.shape); z=canonical(z,(N,)); t=canonical(t,(M.shape[0],))
    if not all(isinstance(v,bytes) for v in (*C,r,h)):return False
    if b==0:
        if a.shape!=(N,) or np.any(a<0) or np.any(a>=q) or not valid(z):return False
        return com.verify(C[1],enc(a),r) and com.verify(C[2],enc((a+z)%q),h)
    if a.shape!=(N//2,) or np.any((a!=0)&(a!=1)):return False
    m=mv(M,z); m=(m-t)%q if b==1 else m
    return com.verify(C[0],enc(a,m),r) and com.verify(C[2 if b==1 else 1],enc(perm(z,a)),h)
def simulate(M,t,b,com):
    N=M.shape[1]; s=swaps(N//2); z=mask(N); dummy=bytes(4*N)
    if b==0:
        w=np.tile([0,1],N//2); w=perm(w,swaps(N//2)); messages=[bytes(4*(N//2+len(t))),enc(z),enc((z+w)%q)]; pair=(z,w); inds=(1,2)
    elif b==1:messages=[enc(s,(mv(M,z)-t)%q),dummy,enc(perm(z,s))];pair=(s,z);inds=(0,2)
    else:messages=[enc(s,mv(M,z)),enc(perm(z,s)),dummy];pair=(s,z);inds=(0,1)
    C,R=zip(*(com.commit(m) for m in messages));return C,(*pair,R[inds[0]],R[inds[1]])

def instance():
    P=projector(); x=rng.integers(0,q,125,dtype=np.int64); bits=((x[:,None]>>np.arange(23))&1).reshape(-1)
    m=128; n=4; A=rng.integers(0,q,(n,m),dtype=np.int64); B=rng.integers(0,q,(n,len(bits)),dtype=np.int64); r=swaps(m)
    c=(A@r+B@bits)%q; y=P@x%q; L=np.repeat(P,23,axis=1)*np.tile(2**np.arange(23),125)%q
    M0=np.block([[B,A],[L,np.zeros((125,m),dtype=np.int64)]]); M=np.zeros((n+125,2*(len(bits)+m)),dtype=np.int64); M[:,::2]=M0
    b=np.r_[bits,r]; w=np.stack([b,1-b],axis=1).reshape(-1); t=np.r_[c,y]
    assert valid(w) and np.array_equal(mv(M,w),t)
    assert np.array_equal(P@((x+(np.eye(125,dtype=np.int64)-P)@mask(125))%q)%q,y)
    return M,t,w

def run():
    serialization_regression()
    M,t,w=instance(); com=DemoHash(); counts={'honest':0,'simulated':0,'tamper_rejected':0};
    for i in range(219):
        one=SingleUseRound(M,w,com); C=one.commitments; b=secrets.randbelow(3); resp=one.answer(b); assert verify(M,t,C,b,resp,com);counts['honest']+=1
        Cs,rs=simulate(M,t,b,com);assert verify(M,t,Cs,b,rs,com);counts['simulated']+=1
        a,z,r,h=resp; z=z.copy(); z[0]=(z[0]+1)%q;assert not verify(M,t,C,b,(a,z,r,h),com);counts['tamper_rejected']+=1
    for challenge in (0,1,2):
        one=SingleUseRound(M,w,com); a,z,r,h=one.answer(challenge)
        assert verify(M,t,one.commitments,challenge,(a.astype(np.uint64),z.astype(np.uint64),r,h),com)
        assert not verify(M,t,one.commitments,challenge,(a,z.astype(float),r,h),com)
        assert not verify(M,t,one.commitments,challenge,(a,z,r,None),com)
        try: one.answer((challenge+1)%3)
        except ValueError: pass
        else: raise AssertionError('round reused')
    assert np.array_equal(mv(M,w.astype(np.uint64)),mv(M,w))
    from concurrent.futures import ThreadPoolExecutor
    for _ in range(32):
        one=SingleUseRound(M,w,com)
        def attempt(b):
            try: return verify(M,t,one.commitments,b,one.answer(b),com)
            except ValueError: return False
        with ThreadPoolExecutor(3) as pool:
            results=list(pool.map(attempt,(0,1,2)))
        assert sum(results)==1, 'concurrent round must emit one response'
    C,st=first(M,w,com); a=respond(st,0); b=respond(st,1); d=respond(st,2);assert all(verify(M,t,C,k,v,com) for k,v in enumerate([a,b,d])); ex=(b[1]-d[1])%q;assert valid(ex) and np.array_equal(mv(M,ex),t) and np.array_equal(ex,w)
    naor=Naor(); C,st=first(M,w,naor); actual=[]
    for b in range(3):
        resp=respond(st,b);assert verify(M,t,C,b,resp,naor);actual.append(b)
    out={'q':q,'shape':list(M.shape),'paired_witness_length':len(w),'test_only_commitment':{'salted_SHAKE':counts,'three_transcript_extraction':True},'naor_full_dimension_all_three_openings':actual,'naor_commitment_bytes_per_round':sum(map(len,C)),'theoretical_rounds':219,'soundness_term':(2/3)**219,'soundness_bits':219*math.log2(1.5),'crs_bad_probability_bound':'2^-256','regression_checks':{'mixed_integer_dtype':True,'malformed_response_rejected':True,'single_use_round':True,'concurrent_round_cases':32},'scope':'synthetic parameters; no production security estimate; Naor SHAKE is an assumed quantum-secure PRG; quantum knowledge extraction not established; no hardware or formal prover execution'}
    print(json.dumps(out,indent=2));return out
if __name__=='__main__':run()
