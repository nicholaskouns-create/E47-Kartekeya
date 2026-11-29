(* E47VariationalAndProjector.v — Coq 8.18 standard-library-only mirror *)
From Coq Require Import ZArith List Lia Ring Arith.Factorial.
Import ListNotations.
Open Scope Z_scope.
Module E47Certificate.
Theorem variational_bound : forall a b e : Z,
  0 <= a -> 0 <= b -> 11664*b <= e ->
  5832*(a+b) <= e+5832*(a-b).
Proof. intros; lia. Qed.
Theorem variational_unique : forall a b e : Z,
  0 <= a -> 0 <= b -> 11664*b <= e ->
  e+5832*(a-b)=0 -> a=0 /\ b=0.
Proof. intros; lia. Qed.
Theorem minimum_value : -5832 * 47 = -274104.
Proof. reflexivity. Qed.
Definition N_P (x : Z) : Z :=
  x*(x-2)*(x-12)*(x-20)*(x-31)*(x-42).
Definition K_poly (x : Z) : Z := (x-6)*(x-30).
Definition R_quot (x : Z) : Z :=
  -x*x*x*x + 71*x*x*x - 1352*x*x + 5488*x + 10080.
Theorem normalizer_eq :
  1814400 = Z.of_nat (Nat.div (fact 10) 2).
Proof. vm_compute. reflexivity. Qed.
Theorem projector_complement_division : forall x : Z,
  1814400 - N_P x = K_poly x * R_quot x.
Proof. intro x. unfold N_P, K_poly, R_quot. ring. Qed.
Theorem ker_K_implies_im_P : forall x : Z,
  K_poly x = 0 -> N_P x = 1814400.
Proof.
  intros x Hk.
  pose proof (projector_complement_division x) as Hdiv.
  rewrite Hk in Hdiv. lia.
Qed.
Theorem projector_spectrum_idempotent :
 Forall (fun x => N_P x * N_P x = 1814400 * N_P x)
  [0;2;6;12;20;30;42].
Proof. repeat constructor; vm_compute; reflexivity. Qed.
End E47Certificate.
Print Assumptions E47Certificate.variational_bound.
Print Assumptions E47Certificate.variational_unique.
Print Assumptions E47Certificate.projector_complement_division.
Print Assumptions E47Certificate.ker_K_implies_im_P.
Print Assumptions E47Certificate.projector_spectrum_idempotent.
