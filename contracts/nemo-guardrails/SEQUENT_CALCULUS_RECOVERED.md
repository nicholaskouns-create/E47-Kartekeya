# INVOKE BY ∧I

## Sequent Calculus Recovered in Invariant Grammar

```text
Γ ⊢ C

G_syn := Issued ∧ InWindow ∧ ToolOk ∧ ArgsOk
X := Bound ∧ Fresh_Σ
Invoke := Candidate ∧ G_syn ∧ X ∧ K

ValidSig(d) ⊢ V_obs(d)
ValidSig(d) ⊬ Invoke

Candidate, G_syn, X, K ⊢ Invoke
Invoke ⇔ Candidate ∧ G_syn ∧ X ∧ K

¬X ⊢ ¬Invoke
¬Fresh_Σ ⊢ ¬X
¬Fresh_Σ ⊢ ¬Invoke

Amnesty(a) ⊢ ¬Active(a)      AX_AMNESTY

Σ ; Γ ⊢ ALLOW ▷ Σ[x.nonce ↦ SPENT]
```

```text
VERDICT  30 of 30  INVOKE BY ∧I
```

Canonical checker: `sequent_calculus_recovered.py`.


Runtime refinement (2026-12-07): K ≡ VerifyKeyBinding(declaration public key, execute_message, key_signature). In this expanded notation Bound means MAC binding, X ≡ Bound ∧ Fresh, and Invoke ≡ Candidate ∧ G_syn ∧ X ∧ K. The original three-factor notation is equivalent only when Bound includes K. ValidSig alone does not imply K or Invoke. Historical check counts below refer to the original abstraction.
