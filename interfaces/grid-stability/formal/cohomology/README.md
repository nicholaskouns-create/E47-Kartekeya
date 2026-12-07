# E47 · Weyl characters, nonlinear invariants and Chevalley–Eilenberg cohomology

## Corrected representation data

The carrier is V₂⊗V₂⊗V₂, dimension 125, and the protected isotypes are J=2,5, not J=1,3. The real Lie algebra su(2) has complexification sl(2,C). The Casimir eigenvalues are 0,2,6,12,20,30,42; the complementary K eigenvalues are 180,112,-108,-140,432. The positive scaled Hamiltonian gK² has optimal step 1/(99144g), g>0. The existing nonlinear bound is an inequality, not a claim of equality of decay factors.

For torus diag(exp(iθ),exp(-iθ)), χ_j=sin((2j+1)θ)/sinθ. Equivalently, for physical rotation angle φ=2θ, χ_j=sin((j+1/2)φ)/sin(φ/2). The Weyl denominator is exp(ρ) times the product over positive roots (1−exp(−α)). The Laurent polynomial χ₂(z)=(z⁻²+z⁻¹+1+z+z²) cubed has weight counts [1,3,6,10,15,18,19,18,15,10,6,3,1]. Adjacent weight differences yield [1,3,5,4,3,2,1]. The Weyl dimension factor 2J+1 then reproduces the concrete census.

## Nonlinear invariant

P=P47, Q=I−P, Γ=I−K²/99144. For x⁺=ΓΦ(x), PΦ(x)=Px and QΦ(x)=N(Qx), with ||N(z)||≤||z||, the protected component is conserved and e⁺≤(15/17)e, V⁺≤(225/289)V, with e=||Qx||, V=e². Zero leakage follows by induction. For M,D>0 and 0≤h≤2M/D the modal map N(z)=(1−hD/M)min(1,|z|)z is nonexpansive. Its 220 exact rational witness is executed separately from the earlier floating-point 220-step vector runs. The exact scalar example enters the nonlinear branch twice; the normalized initial x₀=1/2 also has the compact exact formula x_n=(45/68)^(2^n−1)/2^(2^n). No enormous expanded fractions are required.

Block preservation alone does not imply equivariance under every SU(2) transformation. A radial variant N(z)=(1−hD/M)min(1,||z||)z is SU(2)-equivariant in the invariant norm, because P,Q,Γ commute with the diagonal action and the norm is invariant. The earlier coordinatewise clipping is still a valid dissipative block-preserving map. Actual physical or gravitational identification remains separate.

## New cochain certificate

Work over characteristic zero in the complexified sl(2) basis H,E,F satisfying [H,E]=2E, [H,F]=−2F, [E,F]=H. On spin j use H e_i=2(j−i)e_i, E e_i=(2j−i+1)e_(i−1) for i>0, F e_i=(i+1)e_(i+1) for i<2j. Cochains have component order [], [H,E,F], [HE,HF,EF], [HEF]. The differential matrices are

    d0 = [H; E; F]
    d1 = [[−E,H−2I,0], [−F,0,H+2I], [−I,−F,E]]
    d2 = [F,−E,H]

Define T=H i_H+2F i_E+2E i_F (coefficient actions and contraction on arguments). Then dT+Td=4C=4j(j+1)I. The exact matrices satisfy d²=0. For j>0, T/[4j(j+1)] gives a contracting homotopy: a closed cochain f equals d(Tf/[4j(j+1)]). For E47 the denominators are 24 and 120. This is a concrete finite certificate, not just an appeal to Whitehead's theorem.

## Exact cohomology over C

| Coefficient module | cochain dimensions | ranks d0,d1,d2 | Betti numbers b0,b1,b2,b3 |
|---|---|---|---|
| V2^⊗3 | 125,375,375,125 | 124,251,124 | 1,0,0,1 |
| E47 | 47,141,141,47 | 47,94,47 | 0,0,0,0 |
| Q78 | 78,234,234,78 | 77,157,77 | 1,0,0,1 |
| End(E47) | 2209,6627,6627,2209 | 2180,4447,2180 | 29,0,0,29 |

End(E47) decomposes as 25(V2⊗V2) + 20(V2⊗V5) + 4(V5⊗V5), using self-duality; its commutant is M5(C)⊕M2(C), dimension 29. H¹(g,End E47)=0 says infinitesimal representation deformations are coboundaries, and H²=0 eliminates this coefficient module's degree-two obstruction classes. This is not a proof of rigidity of arbitrary nonlinear dynamics or gravitational equations. For Lie algebra deformations themselves the relevant coefficients are the adjoint module; central extensions use trivial coefficients. The sole trivial sector V0 lies in Q78, not E47.

The Casimir commutes with the representation action, so P,Q and Γ act on coefficients as cochain maps. Projection of the carrier CE complex onto E47 selects an acyclic summand; the stationary filter removes the carrier's trivial-sector cohomology at rate (103/153)^n, while the five-root exact projector annihilates it. The protected subspace is nontrivial as a representation even though its coefficient cohomology vanishes.

## Reproduction and evidence

[Python validator](validate_ce.py), [numerical receipt](ce-receipt.json), [Lean finite checker](CohomologyE47.lean), [Coq finite checker](CohomologyE47.v), [compiler runs](https://github.com/nicholaskouns-create/E47-Kartekeya/actions/workflows/e47-cohomology.yml). The finite checkers certify d² and the scaled Casimir homotopy identity on basis vectors for j=0,…,10 and the Weyl/endomorphism census. The cohomology ranks are exact Python computations on irrep blocks, then direct-sum assembly; the usual linear-extension and homotopy argument interprets the checked identities. No library-level quotient cohomology construction is claimed.

Classical background: [MIT Lie Groups and Lie Algebras lecture notes](https://ocw.mit.edu/courses/18-755-lie-groups-and-lie-algebras-ii-spring-2024/); [Whitehead lemmas and cohomology](https://openmaths.org/courses/RT-LIE/RT-LIE-06.html).
