"""Amplitude-averaged comparison behind FORMALISM.md: coherent amplitude estimation
against independent sampling at matched preparation calls (M forward + M-1 inverse
preparations versus 2M-1 samples), 80%-confidence errors, a in [0.05, 0.95]."""
import json
from pathlib import Path
import numpy as np
from scipy.stats import binom

def p80(err, prob):
    i = np.argsort(err)
    return err[i][np.searchsorted(np.cumsum(prob[i]), 0.8)]

def kernel(d, M):
    d = d - np.round(d)
    out = np.ones_like(d)
    nz = np.abs(d) > 1e-14
    out[nz] = (np.sin(np.pi * M * d[nz]) / (M * np.sin(np.pi * d[nz]))) ** 2
    return out

avals = np.linspace(0.05, 0.95, 901)
rows = []
for M in [64, 256, 1024, 4096]:
    N = 2 * M - 1
    y, k = np.arange(M), np.arange(N + 1)
    ratio, guaranteed = [], []
    for a in avals:
        th = np.arcsin(np.sqrt(a)) / np.pi
        pq = (kernel(th - y / M, M) + kernel(-th - y / M, M)) / 2
        assert abs(pq.sum() - 1) < 1e-9
        q = p80(np.abs(np.sin(np.pi * y / M) ** 2 - a), pq)
        c = p80(np.abs(k / N - a), binom.pmf(k, N, a))
        if q > 0:
            ratio.append(c / q)
        guaranteed.append(c / (2 * np.pi * np.sqrt(a * (1 - a)) / M + np.pi ** 2 / M ** 2))
    ratio = np.array(ratio)
    rows.append(dict(preparation_calls=N, clock=M, amplitudes=len(avals),
                     median_ratio=round(float(np.median(ratio)), 1),
                     p10_ratio=round(float(np.percentile(ratio, 10)), 1),
                     p90_ratio=round(float(np.percentile(ratio, 90)), 1),
                     median_guaranteed_ratio=round(float(np.median(guaranteed)), 1)))
medians = [r['median_ratio'] for r in rows]
assert medians == sorted(medians) and all(1.7 < b / a < 2.3 for a, b in zip(medians, medians[1:]))
out = dict(rows=rows, note='80%-confidence error ratio, classical over coherent, at matched preparation calls')
Path(__file__).with_name('average-receipt.json').write_text(json.dumps(out, indent=2) + '\n')
print(json.dumps(out, indent=2))
