(* Accelerated π brackets — the rational half of the theorem published at
   website/interfaces/city-edge/brouncker/advantage/ (FORMALISM.md).

     t₀ = 1,   tₖ₊₁ = tₖ·(k+1)/(2k+3),   Lₙ = 2∑ₖ₌₀ⁿ tₖ,   Uₙ = Lₙ + 4tₙ₊₁.

   Proved here in exact rationals (Coq standard library, QArith): positivity,
   0 < tₖ₊₁ < tₖ/2, the closed form tₖ·(2k+1)!! = k!, Lₙ strictly increasing,
   Uₙ strictly decreasing, nested brackets, every Lₘ below every Uₙ, the finite
   tail bound Lₘ − Lₙ < 4tₙ₊₁, the exact width Uₙ − Lₙ = 4tₙ₊₁, and
   4tₙ₊₁·2ⁿ ≤ 2 (width ≤ 2·2⁻ⁿ). The identification 2∑tₖ = π is the integral
   argument in FORMALISM.md (Euler's series π/2 = ∑ k!/(2k+1)!!). *)
From Coq Require Import ZArith QArith Lqa Lia.
Open Scope Q_scope.

Definition qn (k : nat) : Q := inject_Z (Z.of_nat k).
(* The step ratio rₖ = (k+1)/(2k+3). *)
Definition r (k : nat) : Q := (qn k + 1) / (2 * qn k + 3).
Fixpoint t (k : nat) : Q := match k with O => 1 | S j => t j * r j end.
Fixpoint L (n : nat) : Q := match n with O => 2 | S j => L j + 2 * t (S j) end.
Definition U (n : nat) : Q := L n + 4 * t (S n).
Fixpoint pow2 (k : nat) : Q := match k with O => 1 | S j => 2 * pow2 j end.
Fixpoint fact (k : nat) : nat := match k with O => 1%nat | S j => (S j * fact j)%nat end.
(* (2k+1)!! = 1·3·5⋯(2k+1) *)
Fixpoint oddfact (k : nat) : nat := match k with O => 1%nat | S j => ((2 * j + 3) * oddfact j)%nat end.

Lemma qn_nonneg : forall k, 0 <= qn k.
Proof. intros k. unfold qn, Qle. simpl. lia. Qed.

Lemma den_pos : forall k, 0 < 2 * qn k + 3.
Proof. intros k. pose proof (qn_nonneg k). lra. Qed.

Lemma r_pos : forall k, 0 < r k.
Proof. intros k. unfold r. apply Qlt_shift_div_l; [apply den_pos|]. pose proof (qn_nonneg k). lra. Qed.

Lemma r_lt_half : forall k, r k < 1 # 2.
Proof. intros k. unfold r. apply Qlt_shift_div_r; [apply den_pos|]. pose proof (qn_nonneg k). lra. Qed.

Lemma r_mul_den : forall k, r k * (2 * qn k + 3) == qn k + 1.
Proof. intros k. unfold r. field. pose proof (den_pos k). intro H0. rewrite H0 in H. discriminate H. Qed.

Lemma t_pos : forall k, 0 < t k.
Proof.
  induction k as [|k IH]; simpl.
  - reflexivity.
  - apply Qmult_lt_0_compat; [exact IH | apply r_pos].
Qed.

(* 0 < tₖ₊₁ < tₖ/2: each term is less than half the one before. *)
Theorem t_ratio : forall k, 0 < t (S k) /\ 2 * t (S k) < t k.
Proof.
  intros k. split; [apply t_pos|].
  pose proof (proj2 (Qmult_lt_l _ _ _ (t_pos k)) (r_lt_half k)) as H.
  simpl. lra.
Qed.

(* Closed form tₖ = k!/(2k+1)!!, cross-multiplied. *)
Theorem t_closed : forall k, t k * inject_Z (Z.of_nat (oddfact k)) == inject_Z (Z.of_nat (fact k)).
Proof.
  induction k as [|k IH].
  - reflexivity.
  - cbn [t oddfact fact].
    rewrite !Nat2Z.inj_mul, !inject_Z_mult.
    replace (Z.of_nat (2 * k + 3)) with (2 * Z.of_nat k + 3)%Z by lia.
    replace (Z.of_nat (S k)) with (Z.of_nat k + 1)%Z by lia.
    rewrite !inject_Z_plus, inject_Z_mult.
    change (inject_Z 2) with 2. change (inject_Z 3) with 3. change (inject_Z 1) with 1.
    transitivity ((t k * inject_Z (Z.of_nat (oddfact k))) * (r k * (2 * qn k + 3))).
    { unfold qn. ring. }
    rewrite IH, r_mul_den. unfold qn. ring.
Qed.

Theorem width : forall n, U n - L n == 4 * t (S n).
Proof. intros n. unfold U. ring. Qed.

Lemma L_step : forall n, L n < L (S n).
Proof. intros n. pose proof (t_pos (S n)). cbn [L]. lra. Qed.

Lemma U_step : forall n, U (S n) < U n.
Proof. intros n. pose proof (proj2 (t_ratio (S n))). unfold U. cbn [L]. lra. Qed.

Lemma L_lt_U : forall n, L n < U n.
Proof. intros n. pose proof (t_pos (S n)). unfold U. lra. Qed.

(* Nested brackets: for n ≤ m, [Lₘ, Uₘ] ⊆ [Lₙ, Uₙ]. *)
Theorem nested : forall n d, L n <= L (n + d) /\ U (n + d) <= U n.
Proof.
  intros n d. induction d as [|d [IH1 IH2]].
  - rewrite Nat.add_0_r. split; apply Qle_refl.
  - rewrite Nat.add_succ_r.
    pose proof (L_step (n + d)). pose proof (U_step (n + d)). split; lra.
Qed.

(* Every lower bound lies below every upper bound. *)
Theorem bracket : forall n m, L m < U n.
Proof.
  intros n m. destruct (Nat.le_ge_cases n m) as [H|H].
  - destruct (Nat.le_exists_sub n m H) as [d [-> _]]. rewrite Nat.add_comm.
    pose proof (nested n d). pose proof (L_lt_U (n + d)). lra.
  - destruct (Nat.le_exists_sub m n H) as [d [-> _]]. rewrite Nat.add_comm.
    pose proof (nested m d). pose proof (L_lt_U (m + d)). lra.
Qed.

(* Finite tail bound: 2∑ₖ₌ₙ₊₁ᵐ tₖ = Lₘ − Lₙ < 4tₙ₊₁ for every m ≥ n. *)
Theorem tail : forall n d, L (n + d) - L n < 4 * t (S n).
Proof. intros n d. pose proof (bracket n (n + d)). unfold U in H. lra. Qed.

Lemma pow2_pos : forall k, 0 < pow2 k.
Proof. induction k as [|k IH]; simpl; [reflexivity | lra]. Qed.

(* tₖ ≤ 2⁻ᵏ, written tₖ·2ᵏ ≤ 1. *)
Theorem t_le_pow : forall k, t k * pow2 k <= 1.
Proof.
  induction k as [|k IH].
  - simpl. discriminate.
  - pose proof (proj2 (Qmult_lt_r _ _ _ (pow2_pos k)) (proj2 (t_ratio k))) as H.
    setoid_replace (t (S k) * pow2 (S k)) with (2 * t (S k) * pow2 k) by (cbn [pow2]; ring).
    lra.
Qed.

(* Width bound: Uₙ − Lₙ = 4tₙ₊₁ ≤ 2·2⁻ⁿ, written 4tₙ₊₁·2ⁿ ≤ 2. *)
Theorem width_le : forall n, 4 * t (S n) * pow2 n <= 2.
Proof.
  intros n. pose proof (t_le_pow (S n)) as H. cbn [pow2] in H.
  setoid_replace (4 * t (S n) * pow2 n) with (2 * (t (S n) * (2 * pow2 n))) by ring.
  lra.
Qed.

Print Assumptions t_ratio.
Print Assumptions t_closed.
Print Assumptions nested.
Print Assumptions bracket.
Print Assumptions tail.
Print Assumptions width.
Print Assumptions width_le.
