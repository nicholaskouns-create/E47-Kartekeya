From Coq Require Import ZArith Lia Ring.
Open Scope Z_scope.
Record frame := Frame { a : Z; b : Z; c : Z; d : Z }.
Definition step (k : Z) (s : frame) : frame :=
  Frame (b s) (2*b s+k*k*a s) (d s) (2*d s+k*k*c s).
Definition det (s : frame) := d s*a s-c s*b s.
Fixpoint state (n : nat) : frame :=
  match n with O => Frame 1 1 0 1 | S j => step (2*Z.of_nat j+1) (state j) end.
Fixpoint sgn (n : nat) : Z :=
  match n with O => 1 | S j => -sgn j end.
Lemma step_ratio : forall k s, b s=k*a s -> b (step k s)=(k+2)*a (step k s).
Proof. intros k s H. cbn [step]. rewrite H. ring. Qed.
Lemma step_det : forall k s, det (step k s)= -(k*k)*det s.
Proof. intros. unfold det, step. cbn. ring. Qed.
Theorem invariant : forall n, b (state n)=(2*Z.of_nat n+1)*a (state n) /\
  det (state n)=sgn n*a (state n)*a (state n).
Proof.
  induction n as [|n [Hr Hd]].
  - cbn. split; reflexivity.
  - change (b (step (2*Z.of_nat n+1) (state n))=(2*Z.of_nat (S n)+1)*a (step (2*Z.of_nat n+1) (state n)) /\
      det (step (2*Z.of_nat n+1) (state n))=(-sgn n)*a (step (2*Z.of_nat n+1) (state n))*a (step (2*Z.of_nat n+1) (state n))).
    split.
    + rewrite step_ratio by exact Hr. rewrite Nat2Z.inj_succ. unfold Z.succ. ring.
    + rewrite step_det, Hd. cbn [step]. rewrite Hr. ring.
Qed.
Theorem positive : forall n, 0<a (state n) /\ 0<b (state n).
Proof.
  induction n as [|n [Ha Hb]].
  - cbn; split; lia.
  - assert (H : 0 < a (state (S n))) by exact Hb.
    split; [exact H|].
    destruct (invariant (S n)) as [Hr _]. rewrite Hr.
    apply Z.mul_pos_pos; [lia|exact H].
Qed.
Theorem telescoping : forall n, (2*Z.of_nat n+1)*det (state n)=sgn n*a (state n)*b (state n).
Proof. intros n. destruct (invariant n) as [Hr Hd]. rewrite Hr,Hd. ring. Qed.
Theorem quantum_readout : forall e o h s : Z, h=e+o -> s=e-o ->
  e+o=h /\ e-o=s /\ h+s=2*e /\ h-s=2*o.
Proof. intros; repeat split; lia. Qed.
Print Assumptions invariant.
Print Assumptions positive.
Print Assumptions telescoping.
Print Assumptions quantum_readout.
