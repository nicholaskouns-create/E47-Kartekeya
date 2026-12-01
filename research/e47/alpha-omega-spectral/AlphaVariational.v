(* ========================================================================== *)
(*  AlphaVariational.v                                                          *)
(*  Alpha from Omega · the variational route, checked by Coq                    *)
(*  KKP-R · Mathematical City · E47-Kartekeya · 1 December 2026                 *)
(*                                                                              *)
(*  Chain:   dS = 0  ->  R_sk  ->  r0 = (1 + w'(r0))^(-1/2)  ->  Z(R0)  ->  1/alpha  *)
(*                                                                              *)
(*  Proved here, for every value of the free data:                             *)
(*    1. 4 pi Tr Z(R) = 125 + 156 pi^2 R^3 / 125  (the two-sector count)        *)
(*    2. E(R) = A R + B/R has exactly one minimiser, R_sk = sqrt(B/A)           *)
(*       = sqrt 2 / (e_s f_pi), and E'(R) = A - B/R^2                           *)
(*    3. E(r) = r + 1/r + w(r):  E'(r) = 1 - 1/r^2 + w'(r), and a stationary    *)
(*       point satisfies r0^2 (1 + w'(r0)) = 1, i.e. r0 = (1 + w'(r0))^(-1/2)   *)
(*    4. 1/alpha at that point = 125 + S (1 + w')^(-k/2), strictly monotone     *)
(*       in w' for every k <> 0                                                 *)
(*    5. every target T > 125 is met by exactly one backreaction w' > -1        *)
(*    6. sign theorem: if 125 < T < 125 + S, that backreaction has the sign     *)
(*       of k                                                                   *)
(*    7. the measured value fixes only r0/chi, never w' and the reference       *)
(*       length l0 separately                                                   *)
(*    8. the recursion 4 pi Tr(Gamma^n Z(R)) tends to 47 for every R            *)
(*    9. the U(1) normalisation can be chosen to give any alpha > 0             *)
(*   10. at the CODATA 2022 value: 125 < T < 125 + S, so the volume reading     *)
(*       (k = 3) needs exactly one backreaction, and it is positive             *)
(*                                                                              *)
(*  Taken as inputs, not proved: the value of w'(r0), which needs the radial    *)
(*  energy W(R) contributed by the remaining UFRME sectors (their potentials    *)
(*  and couplings are left general in the retrieved action); the exponent k;    *)
(*  and the U(1) normalisation. Those are the open premises of the route.       *)
(*                                                                              *)
(*  Coq 8.18, standard library only. Build:  coqc AlphaVariational.v            *)
(* ========================================================================== *)

From Coq Require Import Reals Lra Lia Machin.
Open Scope R_scope.

Ltac nonzero :=
  repeat split;
  first [ exact PI_neq0
        | apply Rgt_not_eq; lra
        | apply Rgt_not_eq; apply sqrt_lt_R0; lra
        | lra ].

(* -------------------------------------------------------------------------- *)
(*  1. Two sectors, one count.                                                  *)
(*     Z(R) = [I + (2 pi^2 R^3/125) Q]/(4 pi) has eigenvalue 1/(4 pi) on the 47   *)
(*     protected states and (1 + 2 pi^2 R^3/125)/(4 pi) on the 78 others.        *)
(*     The factor 1/(4 pi) multiplies both sectors.                             *)
(* -------------------------------------------------------------------------- *)

Theorem two_sector_count_R : forall Rh : R,
  4 * PI * (47 * (1 / (4 * PI)) + 78 * ((1 + 2 * PI ^ 2 * Rh ^ 3 / 125) / (4 * PI)))
  = 125 + 156 * PI ^ 2 * Rh ^ 3 / 125.
Proof. intro Rh. field. exact PI_neq0. Qed.

Corollary two_sector_count :
  4 * PI * (47 * (1 / (4 * PI)) + 78 * (1 / (4 * PI) + PI / 250))
  = 125 + 156 * PI ^ 2 / 125.
Proof. field. exact PI_neq0. Qed.

(* -------------------------------------------------------------------------- *)
(*  2. The Skyrme sector:  E(R) = A R + B/R.                                    *)
(* -------------------------------------------------------------------------- *)

Definition E_sk (A B x : R) : R := A * x + B / x.

Lemma E_sk_derivative : forall A B x, x <> 0 ->
  derivable_pt_lim (E_sk A B) x (A - B / x ^ 2).
Proof.
  intros A B x Hx.
  change (E_sk A B) with (plus_fct (mult_real_fct A id) (div_fct (fct_cte B) id)).
  replace (A - B / x ^ 2)
    with (A * 1 + (0 * id x - 1 * fct_cte B x) / Rsqr (id x)).
  2: { unfold id, fct_cte, Rsqr. field. exact Hx. }
  apply derivable_pt_lim_plus.
  - apply derivable_pt_lim_scal. apply derivable_pt_lim_id.
  - apply derivable_pt_lim_div;
      [ apply derivable_pt_lim_const | apply derivable_pt_lim_id | exact Hx ].
Qed.

Theorem skyrme_radius : forall A B, A > 0 -> B > 0 ->
  let R0 := sqrt (B / A) in
  R0 > 0 /\ A * R0 ^ 2 = B /\
  (forall x, x > 0 -> E_sk A B x - E_sk A B R0 = A * (x - R0) ^ 2 / x) /\
  (forall x, x > 0 -> E_sk A B R0 <= E_sk A B x) /\
  (forall x, x > 0 -> E_sk A B x = E_sk A B R0 -> x = R0).
Proof.
  intros A B HA HB R0.
  assert (HBA : 0 < B / A) by (apply Rdiv_lt_0_compat; lra).
  assert (H0 : R0 > 0) by (apply sqrt_lt_R0; exact HBA).
  assert (H2 : A * R0 ^ 2 = B).
  { unfold R0. simpl. rewrite Rmult_1_r, sqrt_sqrt by lra. field. lra. }
  assert (Hgap : forall x, x > 0 -> E_sk A B x - E_sk A B R0 = A * (x - R0) ^ 2 / x).
  { intros x Hx. unfold E_sk. rewrite <- H2. field. split; lra. }
  split; [exact H0 | split; [exact H2 | split; [exact Hgap | split]]].
  - intros x Hx.
    assert (Hn : 0 <= A * (x - R0) ^ 2 / x).
    { unfold Rdiv. apply Rmult_le_pos.
      - apply Rmult_le_pos; [lra | apply pow2_ge_0].
      - left. apply Rinv_0_lt_compat. exact Hx. }
    specialize (Hgap x Hx). lra.
  - intros x Hx Heq. specialize (Hgap x Hx).
    assert (Hsq : (x - R0) ^ 2 = 0).
    { replace ((x - R0) ^ 2) with ((A * (x - R0) ^ 2 / x) * x / A) by (field; split; lra).
      rewrite <- Hgap, Heq. unfold Rdiv. ring. }
    nra.
Qed.

Theorem skyrme_radius_value : forall e f, e > 0 -> f > 0 ->
  sqrt ((3 * PI ^ 2 / e ^ 2) / (3 * PI ^ 2 * f ^ 2 / 2)) = sqrt 2 / (e * f).
Proof.
  intros e f He Hf.
  replace ((3 * PI ^ 2 / e ^ 2) / (3 * PI ^ 2 * f ^ 2 / 2)) with (2 / ((e * f) * (e * f))).
  2: { field. nonzero. }
  rewrite sqrt_div_alt by (apply Rmult_lt_0_compat; apply Rmult_lt_0_compat; lra).
  rewrite sqrt_square by (apply Rmult_le_pos; lra).
  reflexivity.
Qed.

(* -------------------------------------------------------------------------- *)
(*  3. Backreaction.  r = R/R_sk,  w(r) = W(r R_sk)/(A R_sk),                    *)
(*     E(r) = r + 1/r + w(r).                                                   *)
(* -------------------------------------------------------------------------- *)

Definition E_cal (w : R -> R) (r : R) : R := r + 1 / r + w r.

Lemma E_cal_derivative : forall (w : R -> R) r dw, r <> 0 ->
  derivable_pt_lim w r dw ->
  derivable_pt_lim (E_cal w) r (1 - 1 / r ^ 2 + dw).
Proof.
  intros w r dw Hr Hw.
  change (E_cal w) with (plus_fct (plus_fct id (div_fct (fct_cte 1) id)) w).
  replace (1 - 1 / r ^ 2 + dw)
    with (1 + (0 * id r - 1 * fct_cte 1 r) / Rsqr (id r) + dw).
  2: { unfold id, fct_cte, Rsqr. field. exact Hr. }
  apply derivable_pt_lim_plus; [ apply derivable_pt_lim_plus | exact Hw ].
  - apply derivable_pt_lim_id.
  - apply derivable_pt_lim_div;
      [ apply derivable_pt_lim_const | apply derivable_pt_lim_id | exact Hr ].
Qed.

Lemma stationary_iff : forall r dw, r <> 0 ->
  (1 - 1 / r ^ 2 + dw = 0 <-> r ^ 2 * (1 + dw) = 1).
Proof.
  intros r dw Hr. split; intro H.
  - replace (r ^ 2 * (1 + dw)) with (r ^ 2 * (1 - 1 / r ^ 2 + dw) + 1)
      by (field; exact Hr).
    rewrite H. ring.
  - replace (1 - 1 / r ^ 2 + dw) with ((r ^ 2 * (1 + dw) - 1) / r ^ 2)
      by (field; exact Hr).
    rewrite H. unfold Rdiv. ring.
Qed.

Lemma radius_from_stationarity : forall r dw, r > 0 -> 1 + dw > 0 ->
  (r ^ 2 * (1 + dw) = 1 <-> r = Rpower (1 + dw) (- / 2)).
Proof.
  intros r dw Hr Hd.
  rewrite Rpower_Ropp, Rpower_sqrt by exact Hd.
  assert (Hs : sqrt (1 + dw) > 0) by (apply sqrt_lt_R0; exact Hd).
  assert (Hss : sqrt (1 + dw) * sqrt (1 + dw) = 1 + dw) by (apply sqrt_sqrt; lra).
  set (s := sqrt (1 + dw)) in *.
  split; intro H.
  - assert (Hsr : (s * r) * (s * r) = r ^ 2 * (1 + dw)).
    { replace ((s * r) * (s * r)) with ((s * s) * (r * r)) by ring.
      rewrite Hss. ring. }
    rewrite H in Hsr.
    assert (Hpos : s * r > 0) by (apply Rmult_lt_0_compat; lra).
    assert (Hone : s * r = 1) by nra.
    apply (Rmult_eq_reg_l s); [ | lra ].
    rewrite Rinv_r by lra. exact Hone.
  - rewrite H. rewrite <- Hss. field. lra.
Qed.

(*  The full stationary statement: if w has derivative dw at r0 > 0 and          *)
(*  E'(r0) = 0, then r0 = (1 + dw)^(-1/2).                                      *)
Theorem stationary_radius : forall (w : R -> R) r0 dw,
  r0 > 0 -> 1 + dw > 0 -> derivable_pt_lim w r0 dw ->
  derivable_pt_lim (E_cal w) r0 0 -> r0 = Rpower (1 + dw) (- / 2).
Proof.
  intros w r0 dw Hr Hd Hw H0.
  assert (Hl := E_cal_derivative w r0 dw (Rgt_not_eq _ _ Hr) Hw).
  assert (Hz : 1 - 1 / r0 ^ 2 + dw = 0)
    by (apply (uniqueness_limite (E_cal w) r0); assumption).
  apply (radius_from_stationarity r0 dw Hr Hd).
  apply (stationary_iff r0 dw (Rgt_not_eq _ _ Hr)). exact Hz.
Qed.

(* -------------------------------------------------------------------------- *)
(*  4. The coupling at the stationary point.  The geometric load scales as rho^k  *)
(*     with rho = R0/l0;  k = 3 reads the volume Vol(S^3_R) = 2 pi^2 R^3.         *)
(* -------------------------------------------------------------------------- *)

Definition alpha_inv (Sg k rho : R) : R := 125 + Sg * Rpower rho k.

Theorem coupling_at_stationary_point : forall Sg k dw, 1 + dw > 0 ->
  alpha_inv Sg k (Rpower (1 + dw) (- / 2)) = 125 + Sg * Rpower (1 + dw) (- k / 2).
Proof.
  intros Sg k dw Hd. unfold alpha_inv. rewrite Rpower_mult.
  replace (- / 2 * k) with (- k / 2) by field. reflexivity.
Qed.

Corollary coupling_volume_reading : forall Sg dw, 1 + dw > 0 ->
  125 + Sg * (Rpower (1 + dw) (- / 2)) ^ 3 = 125 + Sg * Rpower (1 + dw) (- 3 / 2).
Proof.
  intros Sg dw Hd.
  rewrite <- Rpower_pow by (unfold Rpower; apply exp_pos).
  rewrite Rpower_mult.
  replace (INR 3) with 3 by (simpl; ring).
  replace (- / 2 * 3) with (- 3 / 2) by field. reflexivity.
Qed.

Lemma coupling_above_125 : forall Sg k d, Sg > 0 ->
  125 < 125 + Sg * Rpower (1 + d) (- k / 2).
Proof.
  intros Sg k d HS.
  assert (Hp : Rpower (1 + d) (- k / 2) > 0) by (unfold Rpower; apply exp_pos).
  nra.
Qed.

Theorem coupling_decreasing : forall Sg k d1 d2, Sg > 0 -> k > 0 -> -1 < d1 < d2 ->
  125 + Sg * Rpower (1 + d2) (- k / 2) < 125 + Sg * Rpower (1 + d1) (- k / 2).
Proof.
  intros Sg k d1 d2 HS Hk [H1 H2].
  apply Rplus_lt_compat_l. apply Rmult_lt_compat_l; [ lra | ].
  unfold Rpower. apply exp_increasing.
  assert (Hln : ln (1 + d1) < ln (1 + d2)) by (apply ln_increasing; lra).
  nra.
Qed.

Theorem coupling_increasing : forall Sg k d1 d2, Sg > 0 -> k < 0 -> -1 < d1 < d2 ->
  125 + Sg * Rpower (1 + d1) (- k / 2) < 125 + Sg * Rpower (1 + d2) (- k / 2).
Proof.
  intros Sg k d1 d2 HS Hk [H1 H2].
  apply Rplus_lt_compat_l. apply Rmult_lt_compat_l; [ lra | ].
  unfold Rpower. apply exp_increasing.
  assert (Hln : ln (1 + d1) < ln (1 + d2)) by (apply ln_increasing; lra).
  nra.
Qed.

(* -------------------------------------------------------------------------- *)
(*  5. Exactly one backreaction for each target.                                *)
(* -------------------------------------------------------------------------- *)

Theorem exactly_one_backreaction : forall Sg k T, Sg > 0 -> k <> 0 -> T > 125 ->
  let q := (T - 125) / Sg in
  let d := Rpower q (- 2 / k) - 1 in
  d > -1 /\ 125 + Sg * Rpower (1 + d) (- k / 2) = T /\
  (forall d', d' > -1 -> 125 + Sg * Rpower (1 + d') (- k / 2) = T -> d' = d).
Proof.
  intros Sg k T HS Hk HT q d.
  assert (Hq : q > 0) by (unfold q; apply Rdiv_lt_0_compat; lra).
  assert (H1d : 1 + d = Rpower q (- 2 / k)) by (unfold d; ring).
  assert (Hpos : Rpower q (- 2 / k) > 0) by (unfold Rpower; apply exp_pos).
  split; [ lra | split ].
  - rewrite H1d, Rpower_mult.
    replace (- 2 / k * (- k / 2)) with 1 by (field; exact Hk).
    rewrite Rpower_1 by exact Hq. unfold q. field. lra.
  - intros d' Hd' Heq.
    assert (Hqd : Rpower (1 + d') (- k / 2) = q).
    { unfold q. apply (Rmult_eq_reg_l Sg); [ | lra ].
      replace (Sg * ((T - 125) / Sg)) with (T - 125) by (field; lra). lra. }
    assert (H1 : 1 + d' = Rpower q (- 2 / k)).
    { rewrite <- Hqd, Rpower_mult.
      replace (- k / 2 * (- 2 / k)) with 1 by (field; exact Hk).
      rewrite Rpower_1 by lra. reflexivity. }
    lra.
Qed.

(* -------------------------------------------------------------------------- *)
(*  6. The sign theorem.  For 0 < q < 1 the required backreaction                *)
(*     q^(-2/k) - 1 has the sign of k: compressive (> 0) when the coupling       *)
(*     grows with the radius, expansive (< 0) when it shrinks with it.           *)
(* -------------------------------------------------------------------------- *)

Theorem backreaction_sign : forall q k, 0 < q < 1 ->
  (k > 0 -> Rpower q (- 2 / k) - 1 > 0) /\ (k < 0 -> Rpower q (- 2 / k) - 1 < 0).
Proof.
  intros q k [Hq0 Hq1].
  assert (Hln : ln q < 0) by (rewrite <- ln_1; apply ln_increasing; lra).
  unfold Rpower. split; intro Hk.
  - assert (Hik : / k > 0) by (apply Rinv_0_lt_compat; lra).
    assert (Hy : - 2 / k * ln q > 0) by (unfold Rdiv; nra).
    assert (He : exp 0 < exp (- 2 / k * ln q)) by (apply exp_increasing; lra).
    rewrite exp_0 in He. lra.
  - assert (Hik : / k < 0) by (apply Rinv_lt_0_compat; lra).
    assert (Hy : - 2 / k * ln q < 0) by (unfold Rdiv; nra).
    assert (He : exp (- 2 / k * ln q) < exp 0) by (apply exp_increasing; lra).
    rewrite exp_0 in He. lra.
Qed.

(* -------------------------------------------------------------------------- *)
(*  7. The measured value fixes r0/chi only.  For every reference length          *)
(*     (chi = e_s f_pi l0 / sqrt 2 > 0) some backreaction meets the target.       *)
(* -------------------------------------------------------------------------- *)

Theorem chi_normalization : forall e f l0, e > 0 -> f > 0 -> l0 > 0 ->
  (sqrt 2 / (e * f)) / l0 = / (e * f * l0 / sqrt 2).
Proof.
  intros e f l0 He Hf Hl.
  assert (Hs : sqrt 2 > 0) by (apply sqrt_lt_R0; lra).
  field. nonzero.
Qed.

Theorem reference_length_tradeoff : forall Sg k T chi,
  Sg > 0 -> k <> 0 -> T > 125 -> chi > 0 ->
  exists d, d > -1 /\ 125 + Sg * Rpower (Rpower (1 + d) (- / 2) / chi) k = T.
Proof.
  intros Sg k T chi HS Hk HT Hchi.
  set (q := (T - 125) / Sg).
  assert (Hq : q > 0) by (unfold q; apply Rdiv_lt_0_compat; lra).
  set (rho := Rpower q (/ k)).
  assert (Hrho : rho > 0) by (unfold rho, Rpower; apply exp_pos).
  set (x := chi * rho).
  assert (Hx : x > 0) by (unfold x; apply Rmult_lt_0_compat; lra).
  assert (Hxx : / (x * x) > 0) by (apply Rinv_0_lt_compat; nra).
  exists (/ (x * x) - 1). split; [ lra | ].
  replace (1 + (/ (x * x) - 1)) with (/ (x * x)) by ring.
  rewrite Rpower_Ropp, Rpower_sqrt by exact Hxx.
  rewrite sqrt_inv, sqrt_square by lra.
  rewrite Rinv_inv.
  replace (x / chi) with rho by (unfold x; field; lra).
  unfold rho. rewrite Rpower_mult.
  replace (/ k * k) with 1 by (field; exact Hk).
  rewrite Rpower_1 by exact Hq. unfold q. field. lra.
Qed.

(* -------------------------------------------------------------------------- *)
(*  8. Coupling dressings: the same radius shift read as a change of the         *)
(*     Skyrme couplings (w = 0).                                                 *)
(* -------------------------------------------------------------------------- *)

Theorem dressing_equivalences : forall A B r, A > 0 -> B > 0 -> r > 0 ->
  sqrt (B / (A / r ^ 2)) = r * sqrt (B / A) /\
  sqrt (B * r ^ 2 / A) = r * sqrt (B / A).
Proof.
  intros A B r HA HB Hr.
  assert (HBA : 0 < B / A) by (apply Rdiv_lt_0_compat; lra).
  split.
  - replace (B / (A / r ^ 2)) with (r * r * (B / A)) by (field; nonzero).
    rewrite sqrt_mult_alt by nra. rewrite sqrt_square by lra. reflexivity.
  - replace (B * r ^ 2 / A) with (r * r * (B / A)) by (field; nonzero).
    rewrite sqrt_mult_alt by nra. rewrite sqrt_square by lra. reflexivity.
Qed.

Theorem dressing_ef : forall e f r, e > 0 -> f > 0 -> r > 0 ->
  sqrt 2 / ((e * f) / r) = r * (sqrt 2 / (e * f)).
Proof. intros e f r He Hf Hr. field. nonzero. Qed.

(* -------------------------------------------------------------------------- *)
(*  9. The recursion moves the coupling, never the attractor.                    *)
(*     Gamma = I - K^2/99144 has eigenvalue 1 on E47 and, on the complement      *)
(*     levels C = 0, 2, 12, 20, 42 (multiplicities 1, 9, 28, 27, 13),            *)
(*     103/153, 10825/12393, 15/17, 9943/12393, -15/17.  Since [Gamma, Z] = 0:   *)
(*     4 pi Tr(Gamma^n Z(R)) = 47 + (1 + 2 pi^2 R^3/125) * levels(n).            *)
(* -------------------------------------------------------------------------- *)

Definition levels (n : nat) : R :=
  1 * (103 / 153) ^ n + 9 * (10825 / 12393) ^ n + 28 * (15 / 17) ^ n
  + 27 * (9943 / 12393) ^ n + 13 * (- (15 / 17)) ^ n.

Definition coupling_trace (Rh : R) (n : nat) : R :=
  47 + (1 + 2 * PI ^ 2 * Rh ^ 3 / 125) * levels n.

Theorem coupling_trace_start : forall Rh,
  coupling_trace Rh 0 = 125 + 156 * PI ^ 2 * Rh ^ 3 / 125.
Proof. intro Rh. unfold coupling_trace, levels. simpl. field. Qed.

Lemma cv_const : forall c, Un_cv (fun _ : nat => c) c.
Proof.
  intros c eps He. exists 0%nat. intros n _. unfold Rdist.
  replace (c - c) with 0 by ring. rewrite Rabs_R0. lra.
Qed.

Lemma cv_geometric : forall x, Rabs x < 1 -> Un_cv (fun n => x ^ n) 0.
Proof.
  intros x Hx eps He. destruct (pow_lt_1_zero x Hx eps He) as [N HN].
  exists N. intros n Hn. unfold Rdist. rewrite Rminus_0_r. apply HN. lia.
Qed.

Lemma levels_vanish : Un_cv levels 0.
Proof.
  assert (G : forall x m, Rabs x < 1 -> Un_cv (fun n => m * x ^ n) 0).
  { intros x m Hx. replace 0 with (m * 0) by ring.
    apply CV_mult; [ apply cv_const | apply cv_geometric; exact Hx ]. }
  unfold levels. replace 0 with (0 + 0 + 0 + 0 + 0) by ring.
  repeat apply CV_plus; apply G.
  - rewrite Rabs_pos_eq by lra. lra.
  - rewrite Rabs_pos_eq by lra. lra.
  - rewrite Rabs_pos_eq by lra. lra.
  - rewrite Rabs_pos_eq by lra. lra.
  - rewrite Rabs_Ropp, Rabs_pos_eq by lra. lra.
Qed.

Theorem coupling_trace_attractor : forall Rh, Un_cv (coupling_trace Rh) 47.
Proof.
  intro Rh.
  assert (Hc : Un_cv (fun n => 47 + (1 + 2 * PI ^ 2 * Rh ^ 3 / 125) * levels n)
                     (47 + (1 + 2 * PI ^ 2 * Rh ^ 3 / 125) * 0)).
  { apply CV_plus; [ apply cv_const | ].
    apply CV_mult; [ apply cv_const | exact levels_vanish ]. }
  rewrite Rmult_0_r, Rplus_0_r in Hc. exact Hc.
Qed.

(* -------------------------------------------------------------------------- *)
(* 10. The U(1) normalisation is free: S_A = -(z/4) Int F^2 gives                *)
(*     alpha = 1/(4 pi z), and every alpha > 0 is reached.                       *)
(* -------------------------------------------------------------------------- *)

Theorem gauge_normalization_free : forall a, a > 0 ->
  exists z, z > 0 /\ 1 / (4 * PI * z) = a.
Proof.
  intros a Ha. assert (HP : PI > 0) by exact PI_RGT_0.
  exists (/ (4 * PI * a)). split.
  - apply Rinv_0_lt_compat. nra.
  - field. nonzero.
Qed.

(* -------------------------------------------------------------------------- *)
(* 11. The CODATA 2022 instance.  T = 137.035999177,  S = 156 pi^2/125.          *)
(*     pi > 3.135 from Machin's formula pi/4 = 2 atan(1/3) + atan(1/7).          *)
(* -------------------------------------------------------------------------- *)

Lemma PI_gt_3135 : 3135 / 1000 < PI.
Proof.
  destruct (PI_2_3_7_ineq 0) as [H _].
  unfold tg_alt, PI_2_3_7_tg, Ratan_seq in H. simpl in H. lra.
Qed.

Definition T_codata : R := 137035999177 / 1000000000.
Definition S_geom : R := 156 * PI ^ 2 / 125.

Theorem codata_bracket : 125 < T_codata < 125 + S_geom.
Proof.
  unfold T_codata, S_geom. assert (HP := PI_gt_3135).
  assert (HP2 : 9828225 / 1000000 < PI ^ 2) by nra.
  split; lra.
Qed.

Theorem codata_signs :
  let q := (T_codata - 125) / S_geom in
  0 < q < 1 /\
  Rpower q (- 2 / 3) - 1 > 0 /\
  Rpower q (- 2 / 1) - 1 > 0 /\
  Rpower q (- 2 / -1) - 1 < 0.
Proof.
  intro q.
  destruct codata_bracket as [Hlo Hhi].
  assert (HS : S_geom > 0) by (unfold S_geom; assert (PI > 0) by exact PI_RGT_0; nra).
  assert (Hq : 0 < q < 1).
  { unfold q. split.
    - apply Rdiv_lt_0_compat; lra.
    - apply (Rmult_lt_reg_r S_geom); [ lra | ].
      unfold Rdiv. rewrite Rmult_assoc, Rinv_l by lra. lra. }
  split; [ exact Hq | ].
  destruct (backreaction_sign q 3 Hq) as [P3 _].
  destruct (backreaction_sign q 1 Hq) as [P1 _].
  destruct (backreaction_sign q (-1) Hq) as [_ M1].
  split; [ apply P3; lra | split; [ apply P1; lra | apply M1; lra ] ].
Qed.

(*  The volume reading at the measured value: exactly one backreaction meets     *)
(*  T_codata, and it is strictly positive (the stationary radius shrinks).       *)
Theorem codata_volume_reading :
  let q := (T_codata - 125) / S_geom in
  let d := Rpower q (- 2 / 3) - 1 in
  d > 0 /\ 125 + S_geom * Rpower (1 + d) (- 3 / 2) = T_codata /\
  (forall d', d' > -1 -> 125 + S_geom * Rpower (1 + d') (- 3 / 2) = T_codata -> d' = d).
Proof.
  intros q d.
  destruct codata_bracket as [Hlo Hhi].
  assert (HS : S_geom > 0) by (unfold S_geom; assert (PI > 0) by exact PI_RGT_0; nra).
  destruct (exactly_one_backreaction S_geom 3 T_codata HS ltac:(lra) Hlo)
    as [_ [Hhit Huniq]].
  destruct codata_signs as [_ [Hpos _]].
  split; [ exact Hpos | split; [ exact Hhit | exact Huniq ] ].
Qed.

(* -------------------------------------------------------------------------- *)
(*  Receipt: the axioms each headline result rests on.                          *)
(* -------------------------------------------------------------------------- *)

Print Assumptions two_sector_count_R.
Print Assumptions skyrme_radius.
Print Assumptions stationary_radius.
Print Assumptions exactly_one_backreaction.
Print Assumptions backreaction_sign.
Print Assumptions reference_length_tradeoff.
Print Assumptions coupling_trace_attractor.
Print Assumptions gauge_normalization_free.
Print Assumptions codata_volume_reading.
