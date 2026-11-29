# E₄₇ × Margulis–Gabber–Galil Infinite Expander Family — Uniform Spectral Coherence Theorem

**2026-11-28 · Mathematical City research note**

## Statement

Let (X_n=\mathbb Z_n^2), (n\ge2). Use the undirected 8-regular Margulis–Gabber–Galil (MGG) multigraph, retaining multiplicity and loops, and set (L_n=8I-A_n\succeq0). Its known expander estimate (for the canonical MGG construction) gives (lambda_2(L_n)\ge 8-5\sqrt2>0), independent of (n). On (H=V_2^{\otimes3}) with (dim H=125), define (C=(J_1+J_2+J_3)^2), (K=(C-6I)(C-30I)), (B=K^2), (E_{47}=\ker B=5V_2\oplus2V_5), and (P_{47}=\operatorname{proj}_{E_{47}}).

[
D_n=L_n\otimes I_{125}+I_{n^2}\otimes B,\qquad
\dim\mathcal H_n=125n^2.
]

The graph is connected (a consequence of the positive spectral-gap estimate). Since both summands are positive semidefinite,
[
\ker D_n=\ker L_n\otimes\ker B
=\operatorname{span}\{\boldsymbol1_{n^2}\}\otimes E_{47},
\qquad \dim\ker D_n=47.
]
The *onsite protected band* has rank (47n^2); the *spatially uniform global kernel* has rank 47. These are distinct.

With onsite gap (Delta(B)=11664), the Kronecker-sum spectrum gives
[
\Delta(D_n)=\min\{\lambda_2(L_n),11664\}
\ge 8-5\sqrt2\approx0.9289321881.
]
The orthogonal projector is
[
\Pi_n=\frac{\boldsymbol1\boldsymbol1^T}{n^2}\otimes P_{47}.
]
Consequently for all (t\ge0),
[
\|e^{-tD_n}-\Pi_n\|_2=e^{-t\Delta(D_n)}
\le e^{-t(8-5\sqrt2)},\qquad
t_\delta\le\frac{\log(1/\delta)}{8-5\sqrt2}.
]
The convergence bound is independent of (n). This is a result about graph Laplacians and a dissipative semigroup, not a physical quantum error-correction guarantee.

## NumPy evidence / provenance

The *supplied* validation summary reports (dim E_{47}=47), (n=11,13,17) graph gaps (2.973,2.186,1.314), analytic onsite contraction values (1.58\cdot10^{-2},2.51\cdot10^{-4},3.97\cdot10^{-6}), and a three-qubit coined-walk statevector experiment. Its referenced files `/workspace/artifacts/expander_family.py` and `/workspace/artifacts/expander_family.md` have not been supplied to this session and are **not** represented as uploaded.

A previous independent analysis in the conversation reported different MGG gap estimates (2.088039,1.987286,1.881552) for the same sizes under its adjacency convention. The two series must be reconciled against exact edge maps, normalization, symmetry, and loop/multiedge handling before treating either as reproduced. Neither finite series is the proof of the infinite-family bound; the analytic expander inequality is.

A coined quantum walk is unitary and thus does *not* by itself converge to the projector by norm contraction; the latter is the heat semigroup (e^{-tD_n}). A coined walk may provide an implementation ingredient subject to additional construction.

## Reproducibility checklist

1. Explicitly list all eight vertex transformations on (mathbb Z_n^2), including inverses, preserving multiedge multiplicities.
2. Build (A_n) as a real symmetric adjacency; check (A_n\mathbf1=8\mathbf1), (A_n=A_n^T), and positive semidefiniteness of (L_n).
3. Reconstruct the 125-dimensional spin-2 triple tensor Casimir and its sector multiplicities; confirm rank (P_{47}=47), (K P_{47}=0), and onsite nonzero gap 11664.
4. Numerically diagonalize small (L_n), document graph definition, tolerances, and exact scaling conventions.
5. Check (ker D_n), projector idempotence, and (\|e^{-tD_n}-\Pi_n\|_2) on tractable instances, preferably avoiding dense (125n^2) matrices.
6. Independently record any coined-walk circuit, register dimensions, unitarity residual, and comparison to dissipative dynamics, without conflating the two.

## Sources / research lineage

- Margulis–Gabber–Galil explicit 8-regular expander construction and uniform eigenvalue bound, stated as the analytic input.
- E₄₇ onsite Casimir spectral selector, the rank-47 kernel and the (K^2) gap.
- Earlier finite FCC × E₄₇ spatial lift; this replaces the spatial factor without modifying the onsite operator.
