# Algebraic Closure of the Coherence Threshold — cubic and convex rank–nullity duality

User-supplied derivation, December 1 2026; exact arithmetic independently checked with SymPy.

C spectrum: 0,2,6,12,20,30,42; dimensions 1,9,25,28,27,22,13.
K spectrum by sector: 180,112,0,108,-140,0,432. Correction: smallest positive K eigenvalue is 108, not 112. The original choice 112 is the j=1 sector, not the gap. K² gap=11664; maximum=186624; optimal step=1/99144; rho=15/17.

Original cubic under stipulated A=-16 and p=-484375/3356418:
7750000 Ω³−15500000 Ω²+14947211 Ω−3840793
=(125Ω−47)(62000Ω²−100688Ω+81719).
Quadratic discriminant −10128238656. Unique real root 47/125. Cubic is reducible; monic minimal polynomial Ω−47/125. p is calibrated at the known root, not independently predicted. The continuum identification and centering convention are assumptions.

## Convex closure
d=125,r=47,q=78. A=−d²/q², p=1.
Λ(Ω)=1/(1−Ω)−d²Ω/q².
Λ′=1/(1−Ω)²−d²/q²; Λ″=2/(1−Ω)³>0.
Stationarity gives (125Ω−47)(125Ω−203)=0, unique physical root 47/125.
λ(Ωc)=484375/285948; Λ(Ωc)=3875/6084; Λ″(Ωc)=1953125/237276.
Uniform λ≥4−15625/6084=8711/6084>0.
General theorem for 0<r<d: unique minimizer r/d on [0,1); uniform strict positivity of λ on (0,1) when r/d<1/2. Rank ratio is encoded in coupling, so this is recovery, not an independent prediction.

## Harmonic SAT refinement
M_n=span{prod_i u_i^(1−x_i)v_i^x_i}, x∈{0,1}^n; dimension 2^n. Restrict all occupation operators to M_n, not full harmonic space. N_i=v_i∂v_i, complement=u_i∂u_i=I−N_i. Fischer inner product gives commuting orthogonal projections. B=K²≥0, ker B=E47; Γ=I−B/99144, ΓP=PΓ=P, complementary norm 15/17. Tensor sum kernel is ker AΦ ⊗ E47; tensor product contraction complement norm ≤max(1−1/m,15/17). Uncoupled registers, no SAT compression.

For m≥1, k=ceil(m(n+1)ln2/2) gives UNSAT squared norm ≤2^(−n−1), SAT squared norm ≥2^(−n). Additive error strictly less than 2^(−n−2) separates with threshold 3·2^(−n−2). Polynomial iteration count and bit precision do not establish polynomial norm evaluation. Exact limiting norm computes #SAT/2^n. Sampling/query bounds refer to unstructured access, not all algorithms. O5 telescoping identity is valid for defined costs and potential; polynomial amortized bound not established. O6 remains open. Product factorization may fail after one step; not every instance loses it.

## Quantum audit scope
User supplied SymPy/NumPy/SciPy/Qiskit audit design: spin matrices, rational coupling Tr(H)=39/100, harmonic limit (78/125)ln2, padded 128 carrier, 256-dimensional Sz.-Nagy dilation and projector dilation, 220 repeated postselected steps, optional cx/u3 synthesis. Qiskit absent in current local runtime; no gate synthesis or physical hardware execution claimed. Numerical implementation should form defect by Hermitian spectral clipping or exact sector values, avoiding sqrtm near zero eigenvalues. Exact survival bound is mathematical; floating-point roundoff can dominate (15/17)^440.