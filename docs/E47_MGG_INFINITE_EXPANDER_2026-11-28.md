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


## Correlation of the interlacing family with the onsite gap

For a finite d-regular graph G, d≥3, the Marcus–Spielman–Srivastava interlacing-family theorem for signed adjacency characteristic polynomials, together with the Godsil–Gutman matching-polynomial identity and Heilmann–Lieb root bound, yields a signing with largest signed eigenvalue ≤ 2√(d−1). For bipartite G, signed spectra are symmetric, so every signed eigenvalue has absolute value ≤ 2√(d−1). The 2-lift spectrum is the union of the old adjacency spectrum and the signed spectrum. Starting from K_{d,d}, iterating such lifts gives an infinite connected bipartite d-regular Ramanujan family. The two-sided signing conclusion uses bipartiteness; it is not asserted for arbitrary regular graphs.

For B≥0 with ker B=E₄₇ on ℂ¹²⁵, define Dₙ=Lₙ⊗I₁₂₅+I⊗B. Write β=Δ(B)>0. Then

Δ(Dₙ)=min{Δ(Lₙ),β} ≥ min{d−2√(d−1),β}.

For the canonical B=K², β=11664; in particular for d=8, Δ(Dₙ)=Δ(Lₙ)≥8−2√7≈2.708497. More generally equality with the spatial gap requires Δ(Lₙ)≤β. The projector Πₙ=(11ᵀ/|V(Gₙ)|)⊗P₄₇ has rank 47, and

‖exp(−tDₙ)−Πₙ‖₂ ≤ exp[−t min{d−2√(d−1),β}].

At fixed degree the Ramanujan adjacency bound is asymptotically optimal by Alon–Boppana. This is a guaranteed rate, not an exact gap for every graph. The earlier FCC finite gap (15−3√5)/2≈4.145898 is larger than the degree-eight Ramanujan lower bound; the advance is uniform scalability, not a demonstrated increase over that finite rate. The FCC and Cartesian cycle graph conventions must remain distinct.

## Ramanujan graph applications and interfaces

- Quantum computation: arithmetic Ramanujan constructions are related to golden gates in compact groups, including SU(2) and PU(3). Efficient covering and approximate unitary designs require a specified gate representation, averaging operator and quantitative mixing/design theorem. A graph Laplacian bound alone does not establish these. The E₄₇ product supplies a uniform dissipative spectral rate while retaining the onsite projector.
- Cryptography: Charles–Goren–Lauter hashes and isogeny constructions motivate a Ramanujan spatial factor. Expansion gives mixing properties, not computational path-finding hardness. The E₄₇ protected band is an algebraic subsystem; confidentiality or a protected classical communication channel requires a separate security model.
- Coding theory: Ramanujan graphs can support expander codes and quantum-code constructions. Distance, rate and decoding guarantees depend on the actual local codes, constraints and decoder; spectral residual contraction alone is not a code-distance certificate.
- Networks and sampling: Ramanujan families provide strong mixing bounds; cutoff theorems have specific hypotheses (including treatment of bipartite periodicity for simple random walks). Sparse degree is preserved, but partition maps and load balance must be recomputed for new graphs. The existing spectral-fabric residual test can be adapted to the new gap without altering the onsite projector.
- Provenance: existing Supabase tables and certificate formats may be reused if their schemas accommodate the new graph identifiers and normalization. No database modification or new certificate execution is claimed here.

## Supersingular isogeny cryptography

Supersingular ℓ-isogeny graphs over characteristic p (ℓ≠p) are arithmetic Ramanujan graph constructions of degree ℓ+1 under appropriate vertex/edge conventions; automorphisms can require weighted adjacency or level structure. The relevant spectral operator must be self-adjoint in its specified measure. Varying p with fixed ℓ gives a growing family; the uniform bound applies when the Ramanujan hypotheses hold. The constant-mode projector uses the stationary measure if the graph is weighted.

SIDH (Jao–De Feo, 2011) used secret isogenies and auxiliary torsion-point images to agree on a shared j-invariant; SIKE was its KEM derivative. In 2022 Castryck–Decru and independent related work broke SIDH/SIKE by exploiting auxiliary information via higher-dimensional abelian varieties. SIDH/SIKE must not be used as secure protocols. The attack does not automatically transfer to CSIDH or other schemes with different public information, but this is not a security proof. General supersingular path finding and endomorphism-ring computation remain distinct research problems; SQIsign is an isogeny-based signature candidate, whose current standardization status is not verified here.

The E₄₇ product uses only the graph spectral property, not the hardness assumption. For a valid regular Ramanujan realization the same min-gap formula holds, with d=ℓ+1 and bound ℓ+1−2√ℓ. The onsite projector remains fixed. No cryptographic security, code distance, gate-design property, or physical implementation follows automatically.

## References

- Godsil–Gutman, On the matching polynomial of a graph (1981).
- Heilmann–Lieb, Theory of monomer-dimer systems (1972).
- Marcus–Spielman–Srivastava, Interlacing Families I: Bipartite Ramanujan Graphs of All Degrees (2015), https://arxiv.org/abs/1304.4132
- Castryck–Decru, An efficient key recovery attack on SIDH (2022), https://eprint.iacr.org/2022/975

This extension is an analytic deduction from established theorems; no new signing search, isogeny computation, quantum simulation, or database write is reported.
