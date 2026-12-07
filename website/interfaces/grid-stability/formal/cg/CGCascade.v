From Coq Require Import ZArith List Bool Reals Lra Psatz.
Require Import ConcreteE47.
Import ListNotations.
Module CGCascade.
Definition spins (l:nat) := filter (fun j => Nat.leb l (j+2) && Nat.leb 2 (j+l) && Nat.leb j (l+2)) (seq 0 7).
Definition multiplicity (j:nat) := length (filter (fun l => existsb (Nat.eqb j) (spins l)) (seq 0 5)).
Theorem cg_multiplicities : map multiplicity (seq 0 7) = [1%nat;3%nat;5%nat;4%nat;3%nat;2%nat;1%nat].
Proof. vm_compute. reflexivity. Qed.
Theorem cg_matches_concrete_census : map (fun j => (multiplicity j*(2*j+1))%nat) (seq 0 7) = map ConcreteE47.multiplicity ConcreteE47.nodes.
Proof. vm_compute. reflexivity. Qed.
Open Scope Z_scope.
Definition positiveSpectrum : list Z := [186624;32400;19600;12544;11664].
Definition annihilatorNumerator (x:Z) := fold_left (fun a l => a*(l-x)) positiveSpectrum 1.
Theorem exact_five_step_mask : forallb (fun c =>
 Z.eqb (annihilatorNumerator (ConcreteE47.ksq c))
 (if Z.eqb c 6 || Z.eqb c 30 then annihilatorNumerator 0 else 0)) ConcreteE47.nodes = true.
Proof. vm_compute. reflexivity. Qed.
Theorem nonzero_denominator : annihilatorNumerator 0 <> 0.
Proof. vm_compute. discriminate. Qed.
Theorem condition_number : 186624=16*11664.
Proof. reflexivity. Qed.
Open Scope R_scope.
Theorem scaled_step_identity (g:R) : 0<g -> (1/(99144*g))*g = 1/99144.
Proof. intro H. field; lra. Qed.
Print Assumptions cg_matches_concrete_census.
Print Assumptions exact_five_step_mask.
Print Assumptions scaled_step_identity.
End CGCascade.
