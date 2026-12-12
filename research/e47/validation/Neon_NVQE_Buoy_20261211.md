# Google Neon · independent N-VQE / E₄₇ multiradix and Buoy validation

Nicholas Shane Kouns, DO · AIMS Research Institute · 2026-12-11

**Provenance.** Google Neon attribution and original 32/32 claim were supplied by the user. The service's own execution receipt was not supplied or independently authenticated. The submitted Python body was transcribed without algorithm changes; two shell invocation examples following it are commands, not Python, and are retained below. Fresh local execution on Python 3.13.5 / NumPy 2.3.5 reproduced 32/32 and 36/36 (68/68 check instances, not 68 distinct theorems). The original source and separate audit remain independent of the prior 20/20 and 66/66 certificates.

## First-principles transfer

ℋ = V₂⊗V₂⊗V₂, dim ℋ = 125; C = Jtot²; K=(C−6I)(C−30I); H=K².
σ(C)=(0,2,6,12,20,30,42), multiplicities=(1,9,25,28,27,22,13).
E₄₇=ker K=5V₂⊕2V₅; P=P₄₇; Q=I−P; δ=min nonzero |σ(K)|=108.
ε⋆=1/99144; ρ⋆=15/17; ‖(I−ε⋆H)ⁿ−P‖₂=(15/17)ⁿ.

Let E=E†, ‖E‖₂≤ε<δ/2, Â=K+E, P̂=1_{(−δ/2,δ/2)}(Â). Weyl's inequality separates the 47 central eigenvalues (|λ|≤ε) from all others (|λ|≥δ−ε). Thus rank P̂=47. For an orthonormal basis V of the central cluster and ÂV=VD, ‖D‖≤ε. KQV=QVD−QEV, so δ‖QV‖≤ε‖QV‖+ε. Equal ranks give ‖P̂−P‖=‖QV‖≤ε/(δ−ε).

For t≥0, the functional calculus gives ‖exp(−tÂ²)−P̂‖₂≤max(1−exp(−tε²),exp(−t(δ−ε)²)). The submitted midpoint is t=1/[ε(δ−ε)]; it is a chosen sample, not necessarily the minimax time. A genuine scale-separated plateau requires ε≪δ−ε; as ε approaches δ/2 the bound weakens. All seven sampled clusters retained rank 47 and satisfied both bounds.

## Multiradix

The quinary lift x ↦ |d₀⟩⊗|d₁⟩⊗|d₂⟩, x=25d₀+5d₁+d₂, is an orthonormal-basis identification ℂ¹²⁵→V₂⊗³. The trace identity Σₓ‖P|x⟩‖²=47 follows from P²=P=P†. 47=(101111)₂=(142)₅=(2F)₁₆=(10)₄₇=(l)₆₄, 108=(413)₅, 125=(1000)₅, 11664=(333124)₅.

## Reconciliation (separate audit)

- The original parser accepts '+' as a sign but '+' is also digit 62 in bases 63 and 64. The supplied sample roundtrips pass; the integer 62 fails in both bases. A companion decoder reserves only '-' as a sign and passes 516,159 roundtrips for all bases 2–64 and integers −4096…4096. The original script is retained unchanged.
- Original check label “late flow drifts to {0}” tests ‖exp(−tÂ²)−P̂‖>0.95, not ‖exp(−tÂ²)‖≈0. At the supplied late time, measured flow norms are 0.997867…–0.999995…. All seven sampled matrices have numerically nonzero minimum |λ|, consistent with eventual zero limit for those samples. In general lim_{t→∞} exp(−tÂ²)=PkerÂ; for E=εQ, kerÂ=E₄₇ and no zero limit follows. The exact finite-window transfer theorem is unaffected.
- Original CLI help states ε<54 but does not enforce 0<ε<54 or unique sweep values. The archived runs use distinct valid positive amplitudes. The original 32/32 label describes default run only.
- This is a classical finite-dimensional Hilbert-space and spectral-flow reconstruction, not execution of an optimization-based VQE, quantum circuit, or hardware QPU. No claim of physical perturbation measurements is made.

## Reproduce

```sh
OPENBLAS_NUM_THREADS=1 python validate_nvqe_e47.py
OPENBLAS_NUM_THREADS=1 python validate_nvqe_e47.py --seed 108 --epsilons 0.5 5 25 50 --out report.json
OPENBLAS_NUM_THREADS=1 python audit_neon_nvqe.py > neon_nvqe_receipt.json
```

See the JSON for every original check, raw numerical result, supplemental audit and environment. Original source SHA-256: `8c739e5464684297ae89fbb1a43d167f56a6a60c5c02051268e6a536da23a4ff`.
