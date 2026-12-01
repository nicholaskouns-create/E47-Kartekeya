# E₄₇ — Heron–Newton Matrix-Sign Recovery and Exact Spectral Invariance

**Research extension:** 2026-12-01 · **Author:** Nicholas Shane Kouns, DO / AIMS Research Institute  
**Related:** [E₄₇ universal invariant](index.html) · [Coherence variational closure](COHERENCE_CLOSURE.md) · [Harmonic polynomial realization](../kkpr-sat-conditional/HARMONIC_SAT_INTERSECTION.md).

## I. Exact operator and spectral data

Let C be the total SU(2) Casimir on V₂⊗³ of dimension 125. Put K=(C−6I)(C−30I) and 𝒜=K²≥0. The distinct eigenvalues are {0,11664,12544,19600,32400,186624}. The zero eigenspace E₄₇ has dimension 47; its orthogonal projector is P₄₇.

Define γ=11664, Λ=186624, c=γ/2=5832, ε*=1/99144, ρ*=15/17. The optimal fixed-step Richardson filter Γ=I−ε*𝒜 satisfies ΓP=PΓ=P and ‖Γⁿ−P‖₂=(15/17)ⁿ.

## II. Heron–Newton matrix-sign theorem

Set X₀=I−𝒜/c, which is invertible. Each kernel eigenvalue maps to +1; all nonzero eigenvalues μ≥γ map to 1−μ/c≤−1. Define

Xₙ₊₁ = (Xₙ + Xₙ⁻¹)/2,  n≥0.

Since X₀ is Hermitian and has no zero eigenvalue, Xₙ is defined at every step, and the scalar eigenvalue iteration converges to +1 for the kernel and −1 on the complement:

S=sgn(X₀)=2P−I,
P = (I+S)/2 = limₙ→∞(I+Xₙ)/2.

Define the commuting Cayley residual Yₙ=(Xₙ−S)(Xₙ+S)⁻¹. Direct algebra gives

Yₙ₊₁=Yₙ², hence Yₙ=Y₀^(2ⁿ).

On a negative scalar eigenspace with X₀=−t, t=μ/c−1≥1, |Y₀|=(t−1)/(t+1)=(μ−2c)/μ. The largest occurs at μ=Λ, and equals (186624−11664)/186624=15/16. At μ=0, Y₀=0. Therefore the **exact spectral-norm recovery error** for all n≥0 is

‖(I+Xₙ)/2−P‖₂ = aₙ/(1−aₙ), where aₙ=(15/16)^(2ⁿ).

The alternate linear scheme has error (15/17)ⁿ. The first n with error below 10⁻¹³ is 9 for Heron and 240 for Richardson. Iteration count is not a wall-clock or quantum-gate cost comparison; Heron steps require a matrix inverse (or equivalent linear solve), whose cost and conditioning must be accounted for separately.

## III. Other exact recovery instruments

For t→∞, e^(−t𝒜)→P. The degree-five polynomial

q₅(𝒜)=∏_{μ∈{11664,12544,19600,32400,186624}}(I−𝒜/μ)

equals P exactly by finite spectral calculus. Therefore

P=limₙΓⁿ=limₜ e^(−t𝒜)=q₅(𝒜)=(I+sgn(cI−𝒜))/2.

## IV. Unitary covariance and SU(2) equivariance

For every W∈U(125) and every function f on the finite spectrum, f(W𝒜W†)=Wf(𝒜)W†. Hence eigenvalues, spectral multiplicities, projector rank and traces, and the optimally chosen Richardson factor ρ*, are invariant under unitary conjugation. Polynomial, exponential, Richardson, and matrix-sign recovery methods all transform covariantly.

Since [C,Jₐ]=0 for collective angular-momentum generators, P=q₅(𝒜), a polynomial in C, obeys [P,Jₐ]=0. The 47-dimensional protected space is globally stable under the collective SU(2) action; individual vectors need not be fixed.

**Cross-domain representation comparison:** the two-spin-½ singlet projector on ℂ²⊗ℂ² is Pₛ=I−C/2 (C eigenvalues 0 and 2), with rank 1. E₄₇ has rank 47 and contains nontrivial SU(2) representations. Both are SU(2)-equivariant spectral projectors, but they are not the same state or dynamical system.

## V. Einstein and Bohm

Einstein's invariance principle is used only as an analogy for representation-independent physical statements. No Lorentz geometry is constructed or derived here. Bohmian guidance is likewise **an interpretive analogy only**: imaginary-time and Richardson evolution are nonunitary contractions, and no Bohmian trajectories or configuration-space dynamics are defined. The EPR–Bohm singlet comparison in IV is a mathematical SU(2) representation example, not an assertion of Bohmian mechanics.

## VI. Reproduction and executed evidence

Run: \`python verify_heron.py\`, using Python 3, NumPy and exact fractions. The validator checks the exact spectra, 47-dimensional kernel, all 0–10 Heron iterates against the closed-form residual, Richardson's threshold, and a seeded Haar-like random-unitary QR conjugation of a diagonal carrier. Results are in [heron_audit.json](heron_audit.json).

Verified results: Heron threshold = 9 iterations; Richardson threshold = 240 iterations, both for projector operator error <10⁻¹³. The largest Frobenius-norm algebraic conjugation residual for the random numerical basis change was 9.341294071408974e−10, measured against matrices with spectral entries up to 186624. The matrix-sign spectral convergence itself is exact over rational arithmetic in the validator. No physical quantum circuit, actual quantum hardware, or matrix-inversion runtime benchmark was executed.

**Validation status:** mathematical identities proved; exact scalar spectral check and 125-dimensional numerical conjugation executed; physical quantum simulation and gate synthesis not attempted for Heron. The E₄₇ kernel and the rank 47 are unchanged by algorithm choice.
