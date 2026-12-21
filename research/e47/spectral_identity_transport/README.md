# Spectral Identity Transport Theorem · E₄₇
KKP-R / Nicholas Shane Kouns, DO — additive formalization.

## First principles

ℋ = V₂⊗V₂⊗V₂. Weight counts w_j on the triple product give spin multiplicities m_j=w_j−w_(j+1) = (1,3,5,4,3,2,1). Sector dimensions are (1,9,25,28,27,22,13). The Casimir eigenvalues are (0,2,6,12,20,30,42).

K=(C−6I)(C−30I); E₄₇=ker K=5V₂⊕2V₅; dim E₄₇=47.

P=N(C)/1814400, N(x)=x(x−2)(x−12)(x−20)(x−31)(x−42). On the finite spectrum, P is 1 at 6 and 30 and 0 elsewhere. Thus P²=P=P†, KP=0, im P=ker K. Γ=I−K²/99144. Its eigenvalue on the kernel is 1 and the maximum complementary absolute eigenvalue is 15/17 (attained at 42). Hence ‖Γⁿ−P‖₂=(15/17)ⁿ and Γⁿ→P.

For an abstract logical space ℒ≅ℂ⁴⁷ and any two isometric embeddings Vₐ,Vᵦ (Vᵢ†Vᵢ=I), define

Pₐ=VₐVₐ†, Pᵦ=VᵦVᵦ†, Tᵦₐ=VᵦVₐ†.

Tᵦₐ†Tᵦₐ=Pₐ and TᵦₐTᵦₐ†=Pᵦ.

ρₐ=VₐρₗVₐ† implies

TᵦₐρₐTᵦₐ†
=Vᵦ(Vₐ†Vₐ)ρₗ(Vₐ†Vₐ)Vᵦ†
=VᵦρₗVᵦ†=ρᵦ.

Vᵦ†ρᵦVᵦ=ρₗ. ∎

T꜀ᵦTᵦₐ=V꜀(Vᵦ†Vᵦ)Vₐ†=T꜀ₐ, hence composition preserves logical identity over any finite sequence. For effect E on ℒ, Eᵢ=VᵢEVᵢ†; by cyclicity Tr(Eₐρₐ)=Tr(Eρₗ)=Tr(Eᵦρᵦ). Effects can be completed with the complementary outcome outside the code. Mixing effects (1−λ)E₁+λE₂ at fixed ρₗ yields probabilities (1−λ)p₁+λp₂. ∎

The partial isometry is defined on the encoded support; a total channel on arbitrary input would require an explicit extension. No physical communication-free transport, personal consciousness, or biological identity transfer is asserted.

## Source and verification boundary

* `validate.py`: exact weighted rational Casimir in a nonorthonormal spin basis, seven spectral projector checks, exact rational abstract isometric transport and Born invariance, independent complex128 orthonormal Casimir and 64-dimensional embedding, fixed-state measurement curve. `python_receipt.json` is actual output.
* `SpectralIdentityTransport.lean`: 14 theorems, core Lean, no Mathlib. The transport/recovery/intertwining theorems are pointwise function-composition identities under explicit left-inverse hypotheses, specialized to isometric embeddings by taking their adjoints. The spectrum certificates assume the stated list; Python reconstructs that list and exact carrier. No theorem claims a full formalization of Hilbert-space spectral analysis or the trace/Born calculation.
* `SpectralIdentityTransport.v`: 14 corresponding standard-library Coq theorems with the same scope.
* `local_validator_receipt.txt`: actual local Python/Lean/Coq execution receipt and source hashes.
* The existing exact projector Python/Lean/Coq validators were replayed from base commit 486a8b964b437d7b4c4202663463b15fdba5f115. The original Lean source failed under Lean 4.19.0 because it used unqualified `mul_eq_zero.mp`; the branch changes only that name to `Int.mul_eq_zero.mp`, and the corrected source compiles. The original Coq and Python files compile/run unchanged.
* Mathematical model of informational invariance only. No identification of ρₗ with a person, or empirical validation of the biological hypotheses of The Eighth Force, is implied.

## Replay
From this directory with Python 3, numpy, sympy, core Lean 4 and standard-library Coq installed:

```sh
python validate.py
lean SpectralIdentityTransport.lean
coqc -q SpectralIdentityTransport.v
bash run_local.sh
```

The final script also checks the sibling existing exact projector suite in a temporary directory. No dependency on HOMEBASE.
