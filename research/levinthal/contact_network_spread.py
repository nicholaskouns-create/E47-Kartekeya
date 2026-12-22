"""Spectral spread R = lmax / lmin+ of contact-network Laplacians of real protein structures.

  python3 contact_network_spread.py            refit and check the published table
  python3 contact_network_spread.py A.pdb ...  measure further structures

C-alpha contact graph, cutoff 7.3 A, one chain per distinct protein. NumPy only.
"""
import json, os, sys
from collections import OrderedDict
import numpy as np

CUT = 7.3
STD = set("ALA ARG ASN ASP CYS GLN GLU GLY HIS ILE LEU LYS MET PHE PRO SER THR TRP TYR VAL MSE".split())
HERE = os.path.dirname(os.path.abspath(__file__))


def chains(path):
    C = OrderedDict()
    for l in open(path, errors="ignore"):
        if l.startswith("ENDMDL"):
            break
        if l[:6] in ("ATOM  ", "HETATM") and l[12:16].strip() == "CA" and l[17:20] in STD and l[16] in " A":
            C.setdefault(l[21], OrderedDict()).setdefault(l[22:27], [float(l[30 + 8*i:38 + 8*i]) for i in range(3)])
    return {k: np.array(list(v.values())) for k, v in C.items()}


def measure(X):
    n = len(X)
    D = np.linalg.norm(X[:, None] - X[None], axis=2)
    A = ((D < CUT) & (D > 0)).astype(float)
    w = np.linalg.eigvalsh(np.diag(A.sum(1)) - A)
    assert (w < 1e-9 * w[-1]).sum() == 1, "contact graph is not connected"
    p = w[1:]
    step = np.linalg.norm(np.diff(X, axis=0), axis=1)
    return dict(N=n, chain_gaps=int((step > 4.3).sum()), backbone_connected=bool((step < CUT).all()),
                max_degree=int(A.sum(1).max()), lmin=float(p[0]), lmax=float(p[-1]), R=float(p[-1] / p[0]),
                fixed_step=int(np.ceil(np.log(1e6) / np.log((p[-1] + p[0]) / (p[-1] - p[0])))),
                chebyshev=int(np.ceil(np.arccosh(1e6) / np.arccosh((p[-1] + p[0]) / (p[-1] - p[0])))),
                distinct=1 + int((np.diff(p) > 1e-8 * p[-1]).sum()))


def fit(rows):
    x, y = np.log([r["N"] for r in rows]), np.log([r["R"] for r in rows])
    X = np.c_[x, np.ones(len(x))]
    c = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ c
    se = np.sqrt(e @ e / (len(x) - 2) / ((x - x.mean())**2).sum())
    return dict(proteins=len(x), exponent=round(float(c[0]), 2), standard_error=round(float(se), 2),
                prefactor=round(float(np.exp(c[1])), 2), r_squared=round(float(1 - e.var() / y.var()), 2))


if __name__ == "__main__":
    if sys.argv[1:]:
        for f in sys.argv[1:]:
            for c, X in chains(f).items():
                if len(X) >= 20:
                    print(os.path.basename(f), c, json.dumps(measure(X)))
        sys.exit()
    d = json.load(open(os.path.join(HERE, "contact_network_spread.json")))
    rows = d["proteins"]
    assert fit(rows) == d["fit"], (fit(rows), d["fit"])
    for r in rows:
        if r["backbone_connected"]:                       # R <= max_degree * N^2 / 2
            assert r["R"] <= r["max_degree"] * r["N"]**2 / 2
    print("fit", d["fit"], "| bound holds on", sum(r["backbone_connected"] for r in rows), "of", len(rows), "chains")
