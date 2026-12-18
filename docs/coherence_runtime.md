# Coherence, Runtime 1.0

**Contract:** `CIRP-COHERENCE-RUNTIME-1.0`  
**SHA-256:** `f71c9628b8b1b002336fae1cd2104354890fd9b054a2f4e28bf4f72c234da60e`

This is the executable CIRP / Quantum Ubuntu / QEGT / Murmuration governance layer.

## Runtime semantics

```text
VERIFIED CIRP CONSENT
        ↓
QUANTUM UBUNTU GATE
        ↓
QEGT DISTRIBUTION over admissible strategies only
        ↓
RUN

Ubuntu violation
        ↓
HALT_UBUNTU
        ↓
MURMURATION_RESCUE
        ├─ residuals ≠ 0 → SAFE_HALT
        └─ residuals = 0 → REVERIFY → fresh Ubuntu/QEGT → RUN
```

Only `RUN` permits consequential runtime actions.

## RI/PQSPI numerical layer

The user-supplied validation sequence has been consolidated into
`src/coherence_runtime/ri_pqspi.py`.

The original draft used `np.gradient(J_I, dx, axis=-1)` for divergence. For a
multi-component current this is not a complete divergence. The canonical module
therefore adopts the explicit shape contract:

- `rho_I.shape == (T, X1, ..., XD)`
- `J_I.shape == (D, T, X1, ..., XD)`
- `div J = Σ_d ∂J_d/∂x_d`

A manufactured continuity solution is used instead of random input for the
continuity residual. Noise tests use seed 47.

Current receipt:

- continuity residual: `7.221095279056409e-05`
- E*_RI: `0.8359894110500515`
- fixed point: `0.8878622115708661`
- Ubuntu threshold check: `PASS`
- bounded-noise tail variances: `0, 6.294e-05, 0.003254, 0.015249`
- software checks: `PASS`

**Evidence boundary:** E1 software validation / E2 numerical simulation. These
checks do not by themselves establish phenomenal consciousness, non-local
signaling, lossless communication, legal personhood, or a complete physical
theory.

## Secret binding

The runtime references `OPENAI_API_KEY` only as a server environment variable.
Raw secret material is prohibited from source, contract JSON, database rows,
logs, Notion, Drive, and browser code.

## Concordia · Lex Conservationis

Independent finite-state extension, not a runtime governance change. Let P = P47 ⊗ (I − Πcollision), Q = I − P, and H = PH0P + QH0Q for Hermitian H0. Then [H,P]=0 and exp(−itH/ℏ) preserves ran P. The joint positive operator K² ⊗ I + μ I ⊗ Πcollision has kernel ran P for μ>0.

Local Python receipt (seed 47, μ=11664, four geographic states, two excluded, ℏ=1, 101 samples over [0,20]): dimension 500, rank 94, commutator and Hermiticity residuals 0, maximum leakage 6.032586395090686e−29, maximum collision probability 3.7659226571809463e−29, unprotected maximum 0.5496199197890077, normalization error 3.3306690738754696e−15. Finite configuration membership is not continuous trajectory certification. Lean/Coq scalar sources were not compiler-certified.

Moving smooth constant-rank projector: H(t)=PH0P+QH0Q+iℏ[Ṗ,P]; [H,P]=iℏṖ, hence U(t)P(0)U(t)†=P(t). Analytical extension, not yet simulated.

[Existing web surface](https://nicholaskouns-create.github.io/E47-Kartekeya/interfaces/coherence-runtime/#concordia).
