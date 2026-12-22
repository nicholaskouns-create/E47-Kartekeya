# E₄₇ as an explicit quantum circuit

Kouns–Killion Paradigm · 22 December 2026

Builds on the [four-phase theorem](E47_Four_Phase_Projector_20261222.md), the [Φ₄ circuit](qsp_phi4/README.md) with its Clebsch–Gordan matrix, and the five-qubit phase discrimination and binary flag of the "Native Quantum Spectral Projection" investigation. The target is

|ψ⟩|0⟩ ↦ P₄₇|ψ⟩|0⟩ + Q₇₈|ψ⟩|1⟩.

## 1 · Two phase bits are enough (proved)

W = exp(2πiC/64) gives the five-bit phase C/2. Its last two bits are 11 exactly on E₄₇:

| J | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| C/2 | 000**00** | 000**01** | 000**11** | 001**10** | 010**10** | 011**11** | 101**01** |

W⁸ = exp(iπC/4) = U is the four-phase unitary. So membership needs two evaluation qubits and the powers U, U², which is 4 controlled powers with uncomputation. The five-qubit register uses 10 and also names the sector.

## 2 · The kernel sectors are the alternating bit strings (proved)

Write J in three bits abc. Then J = 2 is 010 and J = 5 is 101, and on J = 0, …, 6

**J ∈ E₄₇ ⇔ (a ⊕ b)(b ⊕ c) = 1.**

Once a coupled-basis transform has written J into a register, the flag costs one Toffoli gate.

## 3 · The flag on packed labels: 2 Toffolis (proved)

The labels 0–124 fill 7 qubits and leave 3 unused. The function x₀x₁ ⊕ x₂x₃ marks 48 of 128 labels, which holds the 47 kernel states and one unused label. One AND of affine forms can only mark 32, 64 or 96, so two is the minimum AND count. The contiguous 0–46 layout uses 33 Toffolis and 13 qubits; this layout uses 2 Toffolis and 8 qubits.

## 4 · The Clebsch–Gordan step, and the whole circuit compiled (computed)

S couples (V₂⊗V₂) → j₁₂, then (j₁₂⊗V₂) → J. Conservation of M splits it into small blocks: 30 two-level rotations, then 161, **191 in all**. A general 125 × 125 rotation needs 7,750.

Complete circuit S† · flag · S on 8 qubits, synthesised with Qiskit 2.6.3 into CNOT and one-qubit gates:

| connectivity | CNOT | one-qubit | depth |
|---|---|---|---|
| flag alone, all-to-all | 12 | 15 | 19 |
| whole circuit, all-to-all | 14,650 | 23,524 | 28,952 |
| whole circuit, nearest-neighbour line | 34,222 | 23,524 | 45,112 |

The compiled circuit, applied to a seeded random state, matches P₄₇ψ and Q₇₈ψ to 1.1 × 10⁻¹³.

These counts come from generic synthesis of S, which does not use the 191-rotation structure. They are upper bounds, and nearly all of the cost is the basis change.

## 5 · Polynomial route: degree 3, one ancilla (proved and computed)

The six-factor polynomial in C reaches |p| = 9.97 on [0, 42], so it is not directly admissible for QSVT. The four-phase polynomial

p(z) = ¼(1 + iz − z² − iz³)

has |p| ≤ 1 on the whole unit circle, since it averages four unit numbers. That is the condition for generalized quantum signal processing in U, and it carries no parity requirement. Peeling off the rotations numerically gives a sequence of three controlled U and four one-qubit rotations; its zero branch equals P₄₇ψ to 2 × 10⁻¹⁵. The other branch carries sector-dependent phases, so this is the projector as a selected block, while the circuit of §4 returns Q₇₈ψ unchanged.

## Evidence

| result | status |
|---|---|
| §1, §2, §3 bit tests; §5 bound | proved |
| §4 basis change, gate counts, state check; §5 rotation sequence | computed, double precision |
| synthesis from the 191 rotations; fault-tolerant T count; noise; hardware run | untested |

Check: `python3 research/e47/verification/e47_native_quantum_projection.py --compile` (NumPy; Qiskit for the compiled counts)
