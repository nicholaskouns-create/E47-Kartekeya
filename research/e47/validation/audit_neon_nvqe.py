#!/usr/bin/env python3
"""Reproduce the user-attributed Google Neon validator and supplement its scope."""
import hashlib, json, platform, sys
from pathlib import Path
import numpy as np
import validate_nvqe_e47 as v


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def audit(seed, epsilons):
    report=v.run_all(seed, epsilons)
    ops=v.build_e47_operators(); K=ops['K']
    rng=np.random.default_rng(seed+101)
    raw=rng.normal(size=K.shape)+1j*rng.normal(size=K.shape)
    N=(raw+raw.conj().T)/2; N/=np.linalg.norm(N,2)
    for e in epsilons:
        x=np.linalg.eigvalsh(K+e*N)
        t_late=10/e**2
        report['buoy_sweep'][f'eps={e:g}'].update(min_abs_perturbed_eigenvalue=float(np.min(abs(x))), late_flow_norm=float(np.exp(-t_late*np.min(x*x))))
    return report


def main():
    runs=[audit(47,(1.,10.,50.)),audit(108,(.5,5.,25.,50.))]
    ops=v.build_e47_operators(); vals,V=np.linalg.eigh(ops['K']); P=V[:,abs(vals)<1e-8]@V[:,abs(vals)<1e-8].conj().T
    Q=np.eye(125)-P
    # A perturbation confined to the complement preserves the exact kernel.
    e=1.; x=np.linalg.eigvalsh(ops['K']+e*Q)
    # '+' is digit 62 for bases 63 and 64, not an optional positive sign.
    def corrected_decode(s,b):
        if not 2<=b<=64 or not s: raise ValueError('invalid input')
        neg=s.startswith('-'); body=s[1:] if neg else s
        if not body: raise ValueError('missing digits')
        n=0
        for ch in body:
            d=v.DIGIT_TO_VAL.get(ch,-1)
            if not 0<=d<b: raise ValueError('invalid digit')
            n=b*n+d
        return -n if neg else n
    boundary=[]
    for b in (63,64):
        try: original=v.base_to_int(v.int_to_base(62,b),b)
        except ValueError as exc: original=f'ValueError: {exc}'
        boundary.append(dict(base=b,integer=62,encoding=v.int_to_base(62,b),original_decoding=original,corrected_decoding=corrected_decode('+',b)))
    count=0
    for b in range(2,65):
        for n in range(-4096,4097):
            assert corrected_decode(v.int_to_base(n,b),b)==n
            count+=1
    result=dict(attribution='Google Neon — user-supplied attribution; original service execution not independently authenticated',execution='Independent local CPU rerun of supplied source; shell commands excluded from Python file',environment=dict(python=platform.python_version(),numpy=np.__version__,platform=platform.platform()),source_sha256=sha(Path(__file__).with_name('validate_nvqe_e47.py')),runs=runs,combined_check_instances=dict(passed=sum(r['passed'] for r in runs),total=sum(r['total'] for r in runs)),supplement=dict(radix_boundary=boundary,corrected_decoder_roundtrips=count,complement_only_perturbation=dict(epsilon=e,zero_cluster=int(np.sum(abs(x)<1e-8)),description='K+epsilon Q retains exact kernel; no universal drift to zero'),scope='Finite-dimensional CPU linear algebra; not an executed variational quantum eigensolver or QPU experiment.'))
    print(json.dumps(result,indent=2)); assert all(r['status']=='PASS' for r in runs)

if __name__=='__main__': main()
