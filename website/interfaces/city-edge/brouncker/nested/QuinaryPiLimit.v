(* The last link: the exact rational brackets close on pi itself.
   Nicholas Shane Kouns, DO - AIMS Research Institute. Coq 8.18, standard library only.
   PI below is the standard library's pi (twice the first positive zero of cosine). *)
From Coq Require Import Reals Lra Lia Machin ZArith.
Open Scope R_scope.

(* ---------- the exact rational objects ---------- *)
Fixpoint t (k : nat) : R :=
  match k with O => 1 | S j => t j * (INR j + 1) / (2 * INR j + 3) end.
Fixpoint L (n : nat) : R := match n with O => 2 * t 0 | S j => L j + 2 * t (S j) end.
Definition U (n : nat) : R := L n + 4 * t (S n).
(* the nested form 1 + k/(2k+1) * (1 + (k+1)/(2k+3) * ( ... )), d further levels deep *)
Fixpoint nest (d k : nat) : R :=
  match d with O => 1 | S e => 1 + INR k / (2 * INR k + 1) * nest e (S k) end.

(* ---------- I_k as an antiderivative of (1-x^2)^k that vanishes at 0 ---------- *)
Definition q (x : R) := 1 - x * x.
Fixpoint J (k : nat) (x : R) : R :=
  match k with O => x
  | S j => (x * q x ^ S j + 2 * INR (S j) * J j x) / (2 * INR (S j) + 1) end.
Fixpoint P (n : nat) (x : R) : R :=
  match n with O => J 0 x / 2 | S j => P j x + J (S j) x / (2 * 2 ^ S j) end.

Lemma lim_ext : forall f h x l, (forall y, f y = h y) -> derivable_pt_lim f x l -> derivable_pt_lim h x l.
Proof.
  intros f h x l E H eps He. destruct (H eps He) as [d Hd]. exists d. intros u Hu Hl.
  rewrite <- !E. exact (Hd u Hu Hl).
Qed.

Lemma d_q : forall x, derivable_pt_lim q x (- (2 * x)).
Proof.
  intro x. unfold q. replace (- (2 * x)) with (0 - (1 * x + x * 1)) by ring.
  apply (derivable_pt_lim_minus (fct_cte 1) (fun y => y * y)).
  - apply derivable_pt_lim_const.
  - apply (derivable_pt_lim_mult id id); apply derivable_pt_lim_id.
Qed.

Lemma d_qpow : forall k x, derivable_pt_lim (fun y => q y ^ S k) x (INR (S k) * q x ^ k * - (2 * x)).
Proof.
  intros k x.
  apply (derivable_pt_lim_comp q (fun y => y ^ S k) x). { apply d_q. }
  replace (INR (S k) * q x ^ k) with (INR (S k) * q x ^ pred (S k)) by reflexivity.
  apply derivable_pt_lim_pow.
Qed.

Lemma d_J : forall k x, derivable_pt_lim (J k) x (q x ^ k).
Proof.
  induction k as [|k IH]; intro x.
  - cbn. apply derivable_pt_lim_id.
  - pose proof (pos_INR (S k)) as Hp.
    assert (H : derivable_pt_lim
      (fun y => / (2 * INR (S k) + 1) * (y * q y ^ S k + 2 * INR (S k) * J k y)) x
      (/ (2 * INR (S k) + 1) *
        ((1 * q x ^ S k + x * (INR (S k) * q x ^ k * - (2 * x))) + 2 * INR (S k) * q x ^ k))).
    { apply (derivable_pt_lim_scal (fun y => y * q y ^ S k + 2 * INR (S k) * J k y)).
      apply (derivable_pt_lim_plus (fun y => y * q y ^ S k) (fun y => 2 * INR (S k) * J k y)).
      - apply (derivable_pt_lim_mult id (fun y => q y ^ S k)).
        + apply derivable_pt_lim_id. + apply d_qpow.
      - apply (derivable_pt_lim_scal (J k)). apply IH. }
    replace (q x ^ S k) with
      (/ (2 * INR (S k) + 1) *
        ((1 * q x ^ S k + x * (INR (S k) * q x ^ k * - (2 * x))) + 2 * INR (S k) * q x ^ k)).
    + refine (lim_ext _ _ _ _ _ H). intro y. cbn [J]. unfold Rdiv. ring.
    + change (q x ^ S k) with (q x * q x ^ k).
      replace (x * (INR (S k) * q x ^ k * - (2 * x))) with (- (2 * INR (S k)) * (x * x) * q x ^ k) by ring.
      replace (x * x) with (1 - q x) by (unfold q; ring). field. lra.
Qed.

Lemma J_0 : forall k, J k 0 = 0.
Proof. induction k as [|k IH]; [reflexivity|]. cbn [J]. rewrite IH. pose proof (pos_INR (S k)). field. lra. Qed.

(* (2k+1) I_k = 2k I_(k-1) *)
Lemma I_rec : forall k, (2 * INR (S k) + 1) * J (S k) 1 = 2 * INR (S k) * J k 1.
Proof.
  intro k. cbn [J]. replace (q 1) with 0 by (unfold q; ring). rewrite pow_i by lia.
  pose proof (pos_INR (S k)). field. lra.
Qed.

(* t_k = I_k / 2^k *)
Lemma t_J : forall k, J k 1 = t k * 2 ^ k.
Proof.
  induction k as [|k IH]; [cbn; ring|].
  pose proof (I_rec k) as H. pose proof (pos_INR k). rewrite IH in H. rewrite S_INR in H.
  apply (Rmult_eq_reg_l (2 * (INR k + 1) + 1)); [|lra]. rewrite H. cbn [t pow]. field. lra.
Qed.

Lemma P_L : forall n, 4 * P n 1 = L n.
Proof.
  induction n as [|n IH]; [cbn; field|].
  cbn [P L]. rewrite Rmult_plus_distr_l, IH, t_J. field. apply pow_nonzero; lra.
Qed.

Lemma P_0 : forall n, P n 0 = 0.
Proof. induction n as [|n IH]; cbn [P]; [cbn; field|]. rewrite IH, J_0. field. apply pow_nonzero; lra. Qed.

(* the partial geometric series and its exact remainder *)
Fixpoint g (n : nat) (x : R) : R :=
  match n with O => / 2 | S j => g j x + q x ^ S j / (2 * 2 ^ S j) end.

Lemma d_P : forall n x, derivable_pt_lim (P n) x (g n x).
Proof.
  induction n as [|n IH]; intro x.
  - cbn [P g]. replace (/ 2) with (/ 2 * 1) by ring.
    refine (lim_ext _ _ _ _ _ (derivable_pt_lim_scal (J 0) (/2) x 1 (d_J 0 x))).
    intro y. unfold mult_real_fct, Rdiv. ring.
  - cbn [P g]. apply (derivable_pt_lim_plus (P n) (fun y => J (S n) y / (2 * 2 ^ S n))). { apply IH. }
    replace (q x ^ S n / (2 * 2 ^ S n)) with (/ (2 * 2 ^ S n) * q x ^ S n) by (unfold Rdiv; ring).
    refine (lim_ext _ _ _ _ _ (derivable_pt_lim_scal (J (S n)) (/ (2 * 2 ^ S n)) x _ (d_J (S n) x))).
    intro y. unfold mult_real_fct, Rdiv. ring.
Qed.

Lemma geometric_remainder : forall n x, / (1 + x * x) - g n x = (q x / 2) ^ S n / (1 + x * x).
Proof.
  intros n x. assert (Hx : 1 + x * x <> 0) by (pose proof (Rle_0_sqr x); unfold Rsqr in *; lra).
  induction n as [|n IH].
  - cbn [g pow]. unfold q. field. exact Hx.
  - cbn [g]. replace (/ (1 + x * x) - (g n x + q x ^ S n / (2 * 2 ^ S n)))
      with ((/ (1 + x * x) - g n x) - q x ^ S n / (2 * 2 ^ S n)) by ring.
    assert (E : forall m, (q x / 2) ^ m = q x ^ m * / 2 ^ m)
      by (intro m; unfold Rdiv; rewrite Rpow_mult_distr, pow_inv; reflexivity).
    rewrite IH, !E.
    assert (H2 : 2 ^ S n <> 0) by (apply pow_nonzero; lra).
    change (q x ^ S (S n)) with (q x * q x ^ S n). change (2 ^ S (S n)) with (2 * 2 ^ S n).
    replace (x * x) with (1 - q x) in * by (unfold q; ring). field. split; [exact H2|exact Hx].
Qed.

(* ---------- the gap to pi/4 ---------- *)
Lemma gap : forall n, 0 <= PI / 4 - P n 1 <= (/ 2) ^ S n.
Proof.
  intro n. rewrite <- atan_1.
  assert (D : forall c, 0 <= c <= 1 ->
     derivable_pt_lim (fun x => atan x - P n x) c ((q c / 2) ^ S n / (1 + c * c))).
  { intros c _. rewrite <- geometric_remainder.
    apply (derivable_pt_lim_minus atan (P n)); [|apply d_P].
    pose proof (derivable_pt_lim_atan c) as H. unfold Rsqr in H.
    replace (/ (1 + c * c)) with (/ (1 + c ^ 2)) by (f_equal; ring).
    first [exact H | replace (/ (1 + c ^ 2)) with (/ (1 + c * c)) by (f_equal; ring); exact H]. }
  destruct (MVT_cor2 (fun x => atan x - P n x) (fun c => (q c / 2) ^ S n / (1 + c * c)) 0 1 Rlt_0_1 D)
    as [c [E [Hc0 Hc1]]].
  rewrite P_0, atan_0 in E. replace (atan 1 - P n 1) with ((q c / 2) ^ S n / (1 + c * c)) by lra.
  assert (Hq : 0 <= q c / 2 <= / 2) by (unfold q; nra).
  assert (Hp : 0 <= (q c / 2) ^ S n <= (/ 2) ^ S n) by (split; [apply pow_le|apply pow_incr]; lra).
  assert (Hd : 1 <= 1 + c * c) by nra. split.
  - apply Rmult_le_pos; [lra|]. left. apply Rinv_0_lt_compat. lra.
  - apply (Rmult_le_reg_r (1 + c * c)); [lra|]. unfold Rdiv. rewrite Rmult_assoc, Rinv_l by lra.
    pose proof (pow_le (/2) (S n) ltac:(lra)). nra.
Qed.

(* ---------- the ratio, the brackets ---------- *)
Lemma t_pos : forall k, 0 < t k.
Proof.
  induction k as [|k IH]; [cbn; lra|]. cbn [t]. pose proof (pos_INR k).
  apply Rmult_lt_0_compat; [apply Rmult_lt_0_compat; lra | apply Rinv_0_lt_compat; lra].
Qed.
Lemma t_half : forall k, 2 * t (S k) < t k.
Proof.
  intro k. cbn [t]. pose proof (pos_INR k). pose proof (t_pos k).
  apply (Rmult_lt_reg_r (2 * INR k + 3)); [lra|].
  replace (2 * (t k * (INR k + 1) / (2 * INR k + 3)) * (2 * INR k + 3)) with (2 * t k * (INR k + 1)) by (field; lra).
  nra.
Qed.
Theorem ratio : forall k, 0 < t (S k) / t k < / 2.
Proof.
  intro k. pose proof (t_pos k). pose proof (t_pos (S k)). pose proof (t_half k). split.
  - apply Rmult_lt_0_compat; [lra|apply Rinv_0_lt_compat; lra].
  - apply (Rmult_lt_reg_r (t k)); [lra|]. unfold Rdiv. rewrite Rmult_assoc, Rinv_l by lra. lra.
Qed.
Lemma L_step : forall n, L n < L (S n).
Proof. intro n. cbn [L]. pose proof (t_pos (S n)). lra. Qed.
Lemma U_step : forall n, U (S n) < U n.
Proof. intro n. unfold U. cbn [L]. pose proof (t_half (S n)). lra. Qed.
Lemma t_le : forall k, t k <= (/ 2) ^ k.
Proof. induction k as [|k IH]; [cbn; lra|]. pose proof (t_half k). cbn [pow]. lra. Qed.

Lemma L_le_PI : forall n, L n <= PI.
Proof. intro n. pose proof (gap n). pose proof (P_L n). lra. Qed.
Lemma PI_le : forall n, PI <= L n + 4 * (/ 2) ^ S n.
Proof. intro n. pose proof (gap n). pose proof (P_L n). lra. Qed.

Lemma half_cv : forall c e, 0 < e -> exists N, forall n, (N <= n)%nat -> c * (/ 2) ^ n < e.
Proof.
  intros c e He. destruct (pow_lt_1_zero (/ 2) ltac:(rewrite Rabs_right; lra) (e / (Rabs c + 1))) as [N HN].
  { apply Rdiv_lt_0_compat; [lra|pose proof (Rabs_pos c); lra]. }
  exists N. intros n Hn. specialize (HN n Hn). pose proof (Rabs_pos c). pose proof (Rle_abs c).
  assert (Hp : 0 < (/ 2) ^ n) by (apply pow_lt; lra). rewrite Rabs_right in HN by lra.
  apply (Rmult_lt_compat_l (Rabs c + 1)) in HN; [|lra].
  replace ((Rabs c + 1) * (e / (Rabs c + 1))) with e in HN by (field; lra). nra.
Qed.

Lemma U_dec : forall n d, U (n + d) <= U n.
Proof. intros n d. induction d as [|d IH]; [rewrite Nat.add_0_r; lra|]. rewrite Nat.add_succ_r. pose proof (U_step (n + d)). lra. Qed.

Lemma PI_le_U : forall n, PI <= U n.
Proof.
  intro n. apply Rnot_lt_le. intro H.
  destruct (half_cv 4 (PI - U n) ltac:(lra)) as [N HN].
  specialize (HN (S (n + N)) ltac:(lia)). pose proof (PI_le (n + N)). pose proof (U_dec n N).
  unfold U in H1 at 1. pose proof (t_pos (S (n + N))). lra.
Qed.

(* MAIN THEOREM: pi lies strictly inside every rational bracket. *)
Theorem pi_bracket : forall n, L n < PI < U n.
Proof.
  intro n. split.
  - pose proof (L_step n). pose proof (L_le_PI (S n)). lra.
  - pose proof (U_step n). pose proof (PI_le_U (S n)). lra.
Qed.
Theorem bracket_width : forall n, U n - L n = 4 * t (S n) /\ U n - L n <= 2 * (/ 2) ^ n.
Proof. intro n. unfold U. split; [ring|]. pose proof (t_le (S n)). cbn [pow] in H. lra. Qed.

(* pi = 2 * sum t_k *)
Theorem pi_series : Un_cv L PI.
Proof.
  intros e He. destruct (half_cv 2 e He) as [N HN]. exists N. intros n Hn.
  specialize (HN n Hn). pose proof (pi_bracket n). pose proof (proj2 (bracket_width n)).
  unfold R_dist. rewrite Rabs_left; lra.
Qed.

(* ---------- the nested form ---------- *)
Lemma sum_nest : forall d k, t k * nest d (S k) = (L (k + d) - L k) / 2 + t k.
Proof.
  induction d as [|d IH]; intro k; [cbn [nest]; rewrite Nat.add_0_r; field|].
  cbn [nest]. replace (t k * (1 + INR (S k) / (2 * INR (S k) + 1) * nest d (S (S k))))
    with (t k + t (S k) * nest d (S (S k))).
  - rewrite IH. replace (k + S d)%nat with (S k + d)%nat by lia. cbn [L]. field.
  - cbn [t]. rewrite S_INR. pose proof (pos_INR k). field. lra.
Qed.
Theorem nested_form : forall n, L n = 2 * nest n 1.
Proof. intro n. pose proof (sum_nest n 0) as H. cbn [t L Nat.add] in H. lra. Qed.
Theorem pi_nested : Un_cv (fun n => 2 * nest n 1) PI.
Proof. intros e He. destruct (pi_series e He) as [N HN]. exists N. intros n Hn. rewrite <- nested_form. auto. Qed.

(* ---------- the integrals, as Riemann integrals ---------- *)
Lemma riemann_of_lim : forall (F f : R -> R) a b (pr : Riemann_integrable f a b),
  (forall x, derivable_pt_lim F x (f x)) -> continuity f -> a <= b -> RiemannInt pr = F b - F a.
Proof.
  intros F f a b pr HF Hc Hab.
  assert (A : antiderivative f F a b).
  { split; [|exact Hab]. intros x _. exists (exist _ (f x) (HF x)). reflexivity. }
  assert (C0 : forall x, a <= x <= b -> continuity_pt f x) by (intros; apply Hc).
  pose proof (RiemannInt_P29 Hab C0) as B.
  destruct (antiderivative_Ucte f _ _ a b A B) as [c Hc'].
  rewrite (Hc' b), (Hc' a) by lra.
  rewrite (RiemannInt_P20 Hab (FTC_P1 Hab C0) pr). ring.
Qed.

Lemma q_cont : forall k, continuity (fun x => q x ^ k).
Proof.
  intro k. apply derivable_continuous. intro x. destruct k as [|k].
  - exists 0. apply (derivable_pt_lim_const 1).
  - eexists. apply d_qpow.
Qed.
Theorem I_integral : forall k (pr : Riemann_integrable (fun x => (1 - x * x) ^ k) 0 1),
  RiemannInt pr = t k * 2 ^ k.
Proof.
  intros k pr. rewrite (riemann_of_lim (J k) _ 0 1 pr (d_J k) (q_cont k) ltac:(lra)).
  rewrite J_0, t_J. ring.
Qed.
Theorem quarter_pi_integral : forall pr : Riemann_integrable (fun x => / (1 + x * x)) 0 1,
  RiemannInt pr = PI / 4.
Proof.
  intro pr. rewrite (riemann_of_lim atan _ 0 1 pr); [rewrite atan_1, atan_0; ring| | |lra].
  - intro x. pose proof (derivable_pt_lim_atan x) as H. unfold Rsqr in H.
    first [exact H | replace (/ (1 + x * x)) with (/ (1 + x ^ 2)) by (f_equal; ring); exact H].
  - intro x. apply continuity_pt_inv; [|pose proof (Rle_0_sqr x); unfold Rsqr in *; lra].
    apply (continuity_pt_plus (fct_cte 1) (fun y => y * y)).
    + apply continuity_pt_const. intros u v. reflexivity.
    + apply (continuity_pt_mult id id); apply derivable_continuous_pt; apply derivable_pt_id.
Qed.

(* ---------- Brouncker: the integer continuants converge to pi ---------- *)
Fixpoint AA (n : nat) : Z * Z := (* (A_(n-1), A_n) *)
  match n with O => (1, 1)%Z
  | S j => let (a, b) := AA j in (b, 2 * b + (2 * Z.of_nat j + 1) * (2 * Z.of_nat j + 1) * a)%Z end.
Fixpoint BB (n : nat) : Z * Z :=
  match n with O => (0, 1)%Z
  | S j => let (a, b) := BB j in (b, 2 * b + (2 * Z.of_nat j + 1) * (2 * Z.of_nat j + 1) * a)%Z end.
Definition A n := IZR (snd (AA n)). Definition B n := IZR (snd (BB n)).

Lemma A_inv : forall n, IZR (snd (AA n)) = (2 * INR n + 1) * IZR (fst (AA n)) /\ 0 < IZR (fst (AA n)).
Proof.
  induction n as [|n [H Hp]]; [cbn; lra|]. cbn [AA]. destruct (AA n) as [a b]. cbn [fst snd] in *.
  pose proof (pos_INR n). split; [|nra].
  rewrite !plus_IZR, !mult_IZR, !plus_IZR, !mult_IZR, <- !INR_IZR_INZ, S_INR.
  assert (E : (2 * INR n + 1) * (2 * INR n + 1) * IZR a = (2 * INR n + 1) * IZR b) by (rewrite H; ring).
  rewrite E. ring.
Qed.
Lemma det_inv : forall n, IZR (snd (BB n)) * IZR (fst (AA n)) - IZR (fst (BB n)) * IZR (snd (AA n))
  = (-1) ^ n * IZR (fst (AA n)) * IZR (fst (AA n)).
Proof.
  induction n as [|n IH]; [cbn; ring|]. pose proof (proj1 (A_inv n)) as H.
  cbn [AA BB]. destruct (AA n) as [a b], (BB n) as [c d]. cbn [fst snd] in *.
  rewrite !plus_IZR, !mult_IZR, !plus_IZR, !mult_IZR, <- !INR_IZR_INZ.
  replace ((-1) ^ S n) with (- (-1) ^ n) by (cbn; ring).
  replace ((2 * IZR d + (2 * INR n + 1) * (2 * INR n + 1) * IZR c) * IZR b -
    IZR d * (2 * IZR b + (2 * INR n + 1) * (2 * INR n + 1) * IZR a))
    with (- ((2 * INR n + 1) * (2 * INR n + 1)) * (IZR d * IZR a - IZR c * IZR b)) by ring.
  rewrite IH, H. ring.
Qed.
Lemma BA_sum : forall n, B n / A n = sum_f_R0 (tg_alt PI_tg) n.
Proof.
  induction n as [|n IH].
  - unfold A, B, tg_alt, PI_tg. simpl. lra.
  - cbn [sum_f_R0]. rewrite <- IH. pose proof (det_inv (S n)) as D.
    pose proof (A_inv (S n)) as [H Hp]. pose proof (A_inv n) as [H' Hp'].
    unfold A, B, tg_alt, PI_tg. rewrite plus_INR, mult_INR, S_INR. rewrite S_INR in H.
    assert (F1 : fst (AA (S n)) = snd (AA n)) by (cbn [AA]; destruct (AA n); reflexivity).
    assert (F2 : fst (BB (S n)) = snd (BB n)) by (cbn [BB]; destruct (BB n); reflexivity).
    rewrite F1 in *. rewrite F2 in *. pose proof (pos_INR n).
    replace (INR 2) with 2 by (cbn; ring). replace (INR 1) with 1 by reflexivity.
    apply (Rmult_eq_reg_r (IZR (snd (AA (S n))) * IZR (snd (AA n)))); [|rewrite H; nra].
    replace (IZR (snd (BB (S n))) / IZR (snd (AA (S n))) * (IZR (snd (AA (S n))) * IZR (snd (AA n))))
      with (IZR (snd (BB (S n))) * IZR (snd (AA n))) by (field; rewrite H; nra).
    replace (IZR (snd (BB (S n))) * IZR (snd (AA n))) with
      (IZR (snd (BB n)) * IZR (snd (AA (S n))) + (-1) ^ S n * IZR (snd (AA n)) * IZR (snd (AA n))) by lra.
    rewrite H, !S_INR. field. split; lra.
Qed.
Fixpoint oddfact (n : nat) : R := match n with O => 1 | S j => (2 * INR (S j) + 1) * oddfact j end. (* (2n+1)!! *)
Theorem A_double_factorial : forall n, A n = oddfact n.
Proof.
  induction n as [|n IH]; [reflexivity|]. unfold A in *. cbn [oddfact]. rewrite (proj1 (A_inv (S n))).
  replace (fst (AA (S n))) with (snd (AA n)) by (cbn [AA]; destruct (AA n); reflexivity). rewrite IH. reflexivity.
Qed.
Theorem brouncker_pi : Un_cv (fun n => 4 * (B n / A n)) PI.
Proof.
  rewrite <- Alt_PI_eq. unfold Alt_PI. destruct exist_PI as [l Hl].
  intros e He. destruct (Hl (e / 4) ltac:(lra)) as [N HN]. exists N. intros n Hn.
  specialize (HN n Hn). unfold R_dist in *. rewrite BA_sum.
  replace (4 * sum_f_R0 (tg_alt PI_tg) n - 4 * l) with (4 * (sum_f_R0 (tg_alt PI_tg) n - l)) by ring.
  rewrite Rabs_mult, (Rabs_right 4) by lra. lra.
Qed.

Theorem machin : PI = 16 * atan (/ 5) - 4 * atan (/ 239).
Proof. pose proof Machin_4_5_239. lra. Qed.

Print Assumptions pi_bracket.
Print Assumptions pi_series.
Print Assumptions pi_nested.
Print Assumptions I_integral.
Print Assumptions quarter_pi_integral.
Print Assumptions brouncker_pi.
Print Assumptions machin.
