# Sequential Clebsch–Gordan reconstruction and spectral cascade

The diagonal spin-2 action on V2⊗V2⊗V2 yields L=0,…,4 followed by |L−2|≤J≤L+2, −J≤M≤J. The orthonormal change of basis has entries <2 m1,2 m2|L,m1+m2><L,m1+m2;2 m3|J M> in the Condon–Shortley convention. A single (2,2,2) 3j symbol does not describe the full triple-product basis. The Wigner 3j relation can be used for each of the two factors.

C has spectral labels 0,2,6,12,20,30,42 with dimensions 1,9,25,28,27,22,13. K=(C−6I)(C−30I) has eigenvalues 180,112,0,−108,−140,0,432. For H=g K² with g>0, Δ=11664g, M=186624g, κ=16, ε*=1/(99144g), q=15/17. The stated ε*=1/99144 applies to g=1 or the scaled time step εg. The sharp Euclidean operator norm of Γ^n−P is q^n. The error is complementary, not the norm of the protected projection.

## New finite termination
Let a=(186624,32400,19600,12544,11664). Then the polynomial F(t)=∏(1−t/a_i) is exactly 1 at t=0 and 0 at all five positive eigenvalues of K². Thus ∏(I−H/(g a_i))=P. In descending order the surviving eigenspaces see factors in [0,1] at every step; higher eigenvalues have already been annihilated. Individual factors need not be contractions on arbitrary off-trajectory inputs. Exact finite termination assumes the same fixed operator and exact arithmetic; roundoff, spectrum drift or interleaved nonlinear updates require separate bounds. This is distinct from minimax stationary filtering.

## Evidence
- [Reconstruction script](validate_cg.py) and generated [exact sparse matrices](cg-matrices.json), [numerical receipt](cg-receipt.json).
- [Lean](CGCascade.lean) and [Coq](CGCascade.v): exact CG counts compared with the existing certified census, finite polynomial mask, scale identity; the radical-valued change of basis is independently checked by SymPy, not asserted to be mechanized in either prover.
- [Existing concrete spectral certificate](../README_concrete.md) and [nonlinear Euler bridge](../README_nonlinear.md).
- [Public proof source index](proof-index.json): default-branch tree inventory, pinned links, SHA-256, declaration candidates and coverage. Candidate counts are not unique theorems or compilation counts.
- [Compiler and index workflow](https://github.com/nicholaskouns-create/E47-Kartekeya/actions/workflows/e47-cg-cascade.yml).

## Related extension
[Weyl-character reconstruction and Casimir cohomology](../cohomology/README.md): independent weight multiplicity census, explicit Chevalley–Eilenberg homotopy and End(E47) invariant algebra.
