(** Algebraic reciprocal contraction over real scalars.
    Not compiled during this run. *)
From Coq Require Import Reals Ring.
Open Scope R_scope.

Lemma contract_mul : forall (p a b : R),
  p * p = p ->
  (p + a * (1 - p)) * (p + b * (1 - p)) = p + (a * b) * (1 - p).
Proof.
  intros p a b hp.
  replace ((p + a * (1 - p)) * (p + b * (1 - p)))
    with (p + (a * b) * (1 - p) + (1 - a) * (1 - b) * (p * p - p)) by ring.
  rewrite hp. ring.
Qed.

Lemma contract_reciprocal : forall (p a b : R),
  p * p = p -> a * b = 1 ->
  (p + a * (1 - p)) * (p + b * (1 - p)) = 1.
Proof.
  intros p a b hp hab.
  rewrite (contract_mul p a b hp). rewrite hab. ring.
Qed.

Lemma contract_pow : forall (p a : R) (n : nat),
  p * p = p ->
  (p + a * (1 - p)) ^ n = p + a ^ n * (1 - p).
Proof.
  intros p a n hp.
  induction n as [| n IH].
  - simpl. ring.
  - simpl.
    rewrite IH.
    rewrite (contract_mul p a (a ^ n) hp).
    ring.
Qed.
