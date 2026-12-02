#!/usr/bin/env python3
"""Exact rational, three-spin-2 Casimir and 8-qubit block-unitary audit."""
import json
from fractions import Fraction as F
import numpy as np
from scipy.linalg import eigh
from sympy import symbols, Poly, rem

def exact():
    x=symbols('x')
    roots=[0,2,6,12,20,30,42]
    minimal=Poly(x*(x-2)*(x-6)*(x-12)*(x-20)*(x-30)*(x-42),x)
    poly=x*(x-2)*(x-12)*(x-20)*(x-31)*(x-42)/1814400
    values={str(k):str(poly.subs(x,k)) for k in roots}
    assert values=={'0':'0','2':'0','6':'1','12':'0','20':'0','30':'1','42':'0'}
    assert rem(Poly(poly**2-poly,x),minimal).is_zero
    assert rem(Poly((x-6)*(x-30)*poly,x),minimal).is_zero
    p=[F(1)]*47+[F(0)]*78
    q=[1-v for v in p]
    for n in range(7):
        t=[u+F(1,5)**n*v for u,v in zip(p,q)]
        t5=[u+5**n*v for u,v in zip(p,q)]
        assert all(a*b==1 for a,b in zip(t,t5))
        assert sum(z*z for z in t)/125==F(47,125)+F(78,125)*F(1,25)**n
    return dict(casimir_projector_values=values,projector_square_mod_minimal='zero',K_times_projector_mod_minimal='zero',rational_inverse_checks=7,rank=47,dimension=125)

def casimir():
    j=2
    m=np.arange(j,-j-1,-1,dtype=float)
    z=np.diag(m)
    up=np.zeros((5,5),complex)
    for k in range(4):
        v=m[k+1]
        up[k,k+1]=np.sqrt(j*(j+1)-v*(v+1))
    x=(up+up.conj().T)/2
    y=(up-up.conj().T)/(2j)
    I=np.eye(5)
    def total(M):return np.kron(np.kron(M,I),I)+np.kron(np.kron(I,M),I)+np.kron(np.kron(I,I),M)
    X,Y,Z=total(x),total(y),total(z)
    return X@X+Y@Y+Z@Z

def quantum():
    eig,V=eigh(casimir())
    census={k:int(np.sum(abs(eig-k)<1e-7)) for k in (0,2,6,12,20,30,42)}
    assert census=={0:1,2:9,6:25,12:28,20:27,30:22,42:13}
    mask=(abs(eig-6)<1e-7)|(abs(eig-30)<1e-7)
    P=V[:,mask]@V[:,mask].conj().T
    assert np.linalg.norm(P@P-P,'fro')<1e-11
    assert abs(np.trace(P).real-47)<1e-10
    Q=np.eye(125)-P
    T=np.eye(128,dtype=complex)
    S=np.zeros((128,128),complex)
    T[:125,:125]=P+Q/5
    S[:125,:125]=np.sqrt(24)*Q/5
    U=np.block([[T,S],[S,-T]])
    unitarity=float(np.linalg.norm(U.conj().T@U-np.eye(256),'fro'))
    assert unitarity<1e-10
    cases=[]
    for n in (0,1,2,3,5,10,20):
        actual=np.linalg.matrix_power(T[:125,:125],n)
        desired=P+5.0**(-n)*Q
        residual=float(np.linalg.norm(actual-desired,'fro'))
        measured=float(np.trace(actual.conj().T@actual).real/125)
        predicted=float(F(47,125)+F(78,125)*F(1,25)**n)
        assert residual<1e-10 and abs(measured-predicted)<1e-12
        cases.append(dict(n=n,probability=measured,expected=predicted,residual_fro=residual))
    return dict(casimir_spectrum=census,trace_P=float(np.trace(P).real),qubits=8,unitary_shape=[256,256],unitarity_fro=unitarity,postselection=cases)

if __name__=='__main__':
    result=dict(schema='e47-reciprocal-contraction-v1',exact=exact(),quantum=quantum(),lean_compiled=False,coq_compiled=False)
    print(json.dumps(result,indent=2))
    with open('validation/results.json','w') as f:json.dump(result,f,indent=2)
