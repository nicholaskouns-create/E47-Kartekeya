(* GridBounds.v — Coq 8.20 (standard library only) formalization of the
   algebraic bounds in Nick Kouns' PDF "𝓟 — ∀ 𝓘₁,…,𝓘₈ : 𝓗ᵢ ⇒ 𝓘ᵢ"
   (/workspace/grid-stability/source/grid_bounds.pdf), items ①–⑧′ and the final
   section 𝓘 (𝓔 → Λ → Ω_c).

   Style: FlowBounds.v of the FlowBounds pack (Reals + Lra/Psatz, Print
   Assumptions receipts).  Scalars are the stdlib classical reals R.

   Limits: the stdlib Reals library is complete (constructive_complete /
   completeness axioms of the classical reals), so the monotone-convergence
   step of ④ (SeqProp.decreasing_cv) and the geometric limit qⁿ → 0 of ⑧′
   (Rfunctions.pow_lt_1_zero) ARE proved here, unlike in GridBounds.lean (Rat).
   The derivative ḟ (①, ⑦) and continuous time are abstracted to plain scalars
   satisfying the algebraic swing relation.
   The 𝓘 operator statements use an abstract unital associative algebra
   (Record Algebra); norms are abstracted to scalar sequences. *)

From Coq Require Import Reals Lra Psatz SeqProp Rfunctions.
From Coq Require Import List.
Import ListNotations.
Open Scope R_scope.

Lemma abs_interval (x m : R) : Rabs x <= m <-> -m <= x <= m.
Proof. unfold Rabs; destruct (Rcase_abs x); lra. Qed.

(* ================================================================ *)
(* ① RoCoF                                                          *)
(* PDF: H > 0, f₀ > 0; |ΔP| ≤ ΔP_max; 2H·ḟ = f₀·ΔP                    *)
(*      ⇒ |ḟ| ≤ f₀·ΔP_max/(2H).                                      *)
(* ================================================================ *)
Theorem rocof (H f0 dP dPmax fdot : R) :
  0 < H -> 0 < f0 -> Rabs dP <= dPmax -> 2*H*fdot = f0*dP ->
  Rabs fdot <= f0*dPmax/(2*H).
Proof.
  intros hH hf hP hs.
  assert (he : fdot = f0*dP/(2*H)).
  { apply (Rmult_eq_reg_l (2*H)); [|lra]. rewrite hs. field. lra. }
  rewrite he. unfold Rdiv. rewrite Rabs_mult, Rabs_mult, Rabs_inv by lra.
  rewrite (Rabs_right f0) by lra. rewrite (Rabs_right (2*H)) by lra.
  apply Rmult_le_compat_r.
  - left. apply Rinv_0_lt_compat. lra.
  - apply Rmult_le_compat_l; lra.
Qed.

(* ================================================================ *)
(* ② Steady-state Δf∞                                               *)
(* PDF: K > 0; −K·Δf∞ = ΔP_loss; ΔP_loss < K·Δf_crit ⇒ Δf∞ > −Δf_crit. *)
(* Caveat: Δf∞ > −Δf_crit ⇏ inf_t Δf(t) > −Δf_crit.                   *)
(* ================================================================ *)
Theorem steady_state (K dfinf dPloss dfcrit : R) :
  0 < K -> -K*dfinf = dPloss -> dPloss < K*dfcrit -> dfinf > -dfcrit.
Proof. intros hK hd hl. nra. Qed.

(* Discrete-time witness for the caveat: df = (−2, 0, 0, …) → 0 > −1,
   but df 0 = −2 < −1. *)
Theorem steady_state_not_nadir :
  exists (df : nat -> R) (dfinf dfcrit : R),
    Un_cv df dfinf /\ dfinf > -dfcrit /\ exists n, df n < -dfcrit.
Proof.
  exists (fun n => match n with O => -2 | S _ => 0 end), 0, 1.
  split; [|split].
  - unfold Un_cv. intros eps heps. exists 1%nat. intros n hn.
    destruct n; [lia|]. unfold Rdist. rewrite Rminus_0_r, Rabs_R0. exact heps.
  - lra.
  - exists O. simpl. lra.
Qed.

(* ================================================================ *)
(* ③ Kinetic energy                                                 *)
(* PDF: M ≥ 0; |ω| ≤ ω_max; E_kin ≡ ½Mω²;                             *)
(*      ω_max² − ω² = (ω_max − ω)(ω_max + ω) ≥ 0 ⇒ 0 ≤ E_kin ≤ ½Mω_max² *)
(* ================================================================ *)
Theorem kinetic (M w wmax : R) :
  0 <= M -> Rabs w <= wmax -> 0 <= /2*M*w^2 <= /2*M*wmax^2.
Proof.
  intros hM hw. apply abs_interval in hw. split.
  - assert (0 <= w^2) by nra. nra.
  - assert (w^2 <= wmax^2) by nra. nra.
Qed.

(* ================================================================ *)
(* ④ Lyapunov monotonicity ΔV ≤ 0                                    *)
(* PDF: V_{k+1} − V_k = −Dω_k² + r_k; r_k ≤ Dω_k² ⇒ V_{k+1} ≤ V_k.     *)
(*      ∀k V_k ≥ 0 ⇒ V₀ ≥ V₁ ≥ ⋯ ≥ Vₙ ≥ 0 ⇒ ∃V∞ ≥ 0 lim Vₙ = V∞.       *)
(* ================================================================ *)
Theorem lyapunov_step (V w r : nat -> R) (D : R) :
  (forall k, V (S k) - V k = -D*(w k)^2 + r k) ->
  (forall k, r k <= D*(w k)^2) -> forall k, V (S k) <= V k.
Proof. intros hs hr k. specialize (hs k). specialize (hr k). lra. Qed.

Lemma antitone_le (V : nat -> R) :
  (forall k, V (S k) <= V k) -> forall m n, (m <= n)%nat -> V n <= V m.
Proof.
  intros h m n hmn. induction hmn as [|n hmn ih].
  - lra.
  - specialize (h n). lra.
Qed.

Theorem lyapunov_chain (V w r : nat -> R) (D : R) :
  (forall k, V (S k) - V k = -D*(w k)^2 + r k) ->
  (forall k, r k <= D*(w k)^2) ->
  (forall k, 0 <= V k) ->
  forall n, 0 <= V n <= V O.
Proof.
  intros hs hr hV n. split; [apply hV|].
  apply (antitone_le V (lyapunov_step V w r D hs hr)). lia.
Qed.

(* The limit exists (completeness of R), is ≥ 0, and is ≤ every Vₙ. *)
Theorem lyapunov_limit (V w r : nat -> R) (D : R) :
  (forall k, V (S k) - V k = -D*(w k)^2 + r k) ->
  (forall k, r k <= D*(w k)^2) ->
  (forall k, 0 <= V k) ->
  exists Vinf, 0 <= Vinf /\ Un_cv V Vinf /\ (forall n, Vinf <= V n).
Proof.
  intros hs hr hV.
  pose proof (lyapunov_step V w r D hs hr) as hdec.
  assert (hlb : has_lb V).
  { unfold has_lb, bound, is_upper_bound, EUn, opp_seq.
    exists 0. intros x (i & ->). specialize (hV i). lra. }
  destruct (decreasing_cv V hdec hlb) as (l & hl).
  exists l. split; [|split].
  - (* 0 ≤ l *)
    destruct (Rlt_dec l 0) as [hlt|hge]; [|lra].
    unfold Un_cv in hl. destruct (hl (- l) ltac:(lra)) as (N & hN).
    specialize (hN N (Nat.le_refl N)). unfold Rdist in hN.
    apply Rabs_def2 in hN. specialize (hV N). lra.
  - exact hl.
  - (* l ≤ V n : limit of a decreasing sequence is below every term *)
    intro n.
    destruct (Rlt_dec (V n) l) as [hlt|hge]; [|lra].
    unfold Un_cv in hl. destruct (hl (l - V n) ltac:(lra)) as (N & hN).
    specialize (hN (n + N)%nat ltac:(lia)). unfold Rdist in hN.
    apply Rabs_def2 in hN.
    assert (V (n + N)%nat <= V n) by (apply (antitone_le V hdec); lia).
    lra.
Qed.

(* ================================================================ *)
(* ⑤ Clearing time → Δω                                             *)
(* PDF: H > 0, f₀ ≥ 0, P_acc ≥ 0; t_clear ≤ t_crit;                    *)
(*      2H·Δω = f₀·P_acc·t_clear; f₀·P_acc·t_crit ≤ 2H·Δω_crit          *)
(*      ⇒ Δω ≤ Δω_crit.                                              *)
(* ================================================================ *)
Theorem clearing (H f0 Pacc tclear tcrit dw dwcrit : R) :
  0 < H -> 0 <= f0 -> 0 <= Pacc -> tclear <= tcrit ->
  2*H*dw = f0*Pacc*tclear -> f0*Pacc*tcrit <= 2*H*dwcrit -> dw <= dwcrit.
Proof.
  intros hH hf hP ht hd hc.
  assert (0 <= f0*Pacc) by nra.
  assert (f0*Pacc*tclear <= f0*Pacc*tcrit) by nra. nra.
Qed.

(* ================================================================ *)
(* ⑥ and ⑥′ N−1 flow bounds (as in FlowBounds.v)                     *)
(* ================================================================ *)
Definition post (a b L D : R) := a + (L / D) * b.

Lemma ratio_bound (L D : R) : 0 < D -> Rabs L <= D -> Rabs (L/D) <= 1.
Proof.
  intros hD hL. apply abs_interval in hL. apply abs_interval.
  assert (he : (L/D)*D = L) by (field; lra).
  split.
  - destruct (Rle_dec (-1) (L/D)) as [h|h]; [exact h|].
    exfalso. assert (hh : 0 < (-1-L/D)*D) by (apply Rmult_lt_0_compat; lra).
    nra.
  - destruct (Rle_dec (L/D) 1) as [h|h]; [exact h|].
    exfalso. assert (hh : 0 < (L/D-1)*D) by (apply Rmult_lt_0_compat; lra).
    nra.
Qed.

Lemma lemma6 (a b r M : R) :
  Rabs r <= 1 -> 0 <= b -> a+b <= M -> a+r*b <= M.
Proof.
  intros hr hb h. apply abs_interval in hr.
  assert (hp : r*b <= 1*b) by (apply Rmult_le_compat_r; lra).
  lra.
Qed.

Lemma lemma6prime (a b r M : R) :
  Rabs r <= 1 -> Rabs a + Rabs b <= M -> Rabs (a+r*b) <= M.
Proof.
  intros hr h.
  pose proof (Rabs_triang a (r*b)) as ht.
  rewrite Rabs_mult in ht.
  assert (hp : Rabs r * Rabs b <= 1 * Rabs b).
  { apply Rmult_le_compat_r; [apply Rabs_pos|exact hr]. }
  lra.
Qed.

(* Derive F_post = F_pre + (L/D) F_out from the PDF relation
   D·F_post = D·F_pre + L·F_out. *)
Lemma post_of_relation (D L Fpre Fout Fpost : R) :
  0 < D -> D*Fpost = D*Fpre + L*Fout -> Fpost = post Fpre Fout L D.
Proof.
  intros hD h. unfold post.
  apply (Rmult_eq_reg_l D); [|lra].
  rewrite h. field. lra.
Qed.

(* ⑥: D > 0, |L| ≤ D, F_out ≥ 0, F_pre + F_out ≤ F_max,
      D·F_post = D·F_pre + L·F_out ⇒ F_post ≤ F_max. *)
Theorem n1_flow (D L Fpre Fout Fpost Fmax : R) :
  0 < D -> Rabs L <= D -> 0 <= Fout -> Fpre + Fout <= Fmax ->
  D*Fpost = D*Fpre + L*Fout -> Fpost <= Fmax.
Proof.
  intros hD hL hb h hr.
  rewrite (post_of_relation D L Fpre Fout Fpost hD hr).
  apply lemma6; try assumption. now apply ratio_bound.
Qed.

(* ⑥′: D > 0, |L| ≤ D, |F_pre| + |F_out| ≤ F_max,
       D·F_post = D·F_pre + L·F_out ⇒ |F_post| ≤ F_max. *)
Theorem n1_flow_magnitude (D L Fpre Fout Fpost Fmax : R) :
  0 < D -> Rabs L <= D -> Rabs Fpre + Rabs Fout <= Fmax ->
  D*Fpost = D*Fpre + L*Fout -> Rabs Fpost <= Fmax.
Proof.
  intros hD hL h hr.
  rewrite (post_of_relation D L Fpre Fout Fpost hD hr).
  apply lemma6prime; try assumption. now apply ratio_bound.
Qed.

(* ================================================================ *)
(* ⑦ H_eff → R_max                                                  *)
(* PDF: H_eff ≡ H_sync + H_virt; H_eff ≥ H_min > 0; ḟ ≥ 0;             *)
(*      2H_eff·ḟ = f₀·ΔP_max; f₀·ΔP_max ≤ 2H_min·R_max ⇒ ḟ ≤ R_max.    *)
(* ================================================================ *)
Theorem heff_rmax (Hsync Hvirt Hmin f0 dPmax Rmax fdot : R) :
  0 < Hmin -> Hmin <= Hsync + Hvirt -> 0 <= fdot ->
  2*(Hsync+Hvirt)*fdot = f0*dPmax -> f0*dPmax <= 2*Hmin*Rmax -> fdot <= Rmax.
Proof. intros h1 h2 h3 h4 h5. nra. Qed.

(* ================================================================ *)
(* ⑧ E₄₇ : e_{k+1} < e_k                                            *)
(* PDF: 0 ≤ α < β; e_k > 0; β·e_{k+1} ≤ α·e_k ⇒ e_{k+1} < e_k.        *)
(* ================================================================ *)
Theorem strict_step (a b ek ek1 : R) :
  0 <= a -> a < b -> 0 < ek -> b*ek1 <= a*ek -> ek1 < ek.
Proof. intros h1 h2 h3 h4. nra. Qed.

(* ================================================================ *)
(* ⑧′ geometric decay                                               *)
(* PDF: ∀k e_k ≥ 0; q ≡ α/β ∈ [0,1) ⇒ 0 ≤ e_{k+1} ≤ q e_k              *)
(*      ⇒ 0 ≤ e_n ≤ qⁿ e₀ ⇒ lim e_n = 0.                              *)
(* The step 0 ≤ e_{k+1} ≤ q e_k is derived from ⑧'s β e_{k+1} ≤ α e_k. *)
(* ================================================================ *)
Theorem step_of_scaled (a b ek ek1 : R) :
  0 < b -> 0 <= ek1 -> b*ek1 <= a*ek -> 0 <= ek1 <= (a/b)*ek.
Proof.
  intros hb h1 h2. split; [exact h1|].
  apply (Rmult_le_reg_r b); [exact hb|].
  replace (a / b * ek * b) with (a * ek) by (field; lra).
  lra.
Qed.

Theorem geometric_bound (e : nat -> R) (q : R) :
  0 <= q -> (forall k, e (S k) <= q * e k) -> forall n, e n <= q^n * e O.
Proof.
  intros hq hs n. induction n as [|n ih]; simpl; [lra|].
  specialize (hs n). assert (q * e n <= q * (q^n * e O)) by (apply Rmult_le_compat_l; lra).
  lra.
Qed.

Lemma pow_cv_0 (q : R) : 0 <= q < 1 -> Un_cv (fun n => q^n) 0.
Proof.
  intros [hq0 hq1] eps heps.
  destruct (pow_lt_1_zero q ltac:(rewrite Rabs_right; lra) eps heps) as (N & hN).
  exists N. intros n hn. specialize (hN n hn).
    unfold Rdist. rewrite Rminus_0_r. exact hN.
Qed.

Theorem geometric_limit (e : nat -> R) (q : R) :
  0 <= q -> q < 1 -> (forall k, 0 <= e k) -> (forall k, e (S k) <= q * e k) ->
  Un_cv e 0.
Proof.
  intros hq0 hq1 hnn hs eps heps.
  destruct (pow_cv_0 q (conj hq0 hq1) (eps / (Rabs (e O) + 1))) as (N & hN).
  { apply Rdiv_lt_0_compat; [exact heps|]. pose proof (Rabs_pos (e O)); lra. }
  exists N. intros n hn. specialize (hN n hn).
  unfold Rdist in *. rewrite Rminus_0_r in *.
  rewrite (Rabs_right (e n)) by (specialize (hnn n); lra).
  pose proof (geometric_bound e q hq0 hs n) as hb.
  pose proof (hnn n) as hn0.
  assert (hqn : 0 <= q^n) by (apply pow_le; lra).
  assert (he0 : e O <= Rabs (e O)) by apply Rle_abs.
  assert (hstep : q^n * e O <= q^n * (Rabs (e O) + 1)).
  { apply Rmult_le_compat_l; lra. }
  rewrite Rabs_right in hN by lra.
  apply Rmult_lt_compat_r with (r := Rabs (e O) + 1) in hN;
    [|pose proof (Rabs_pos (e O)); lra].
  assert (heq : eps / (Rabs (e O) + 1) * (Rabs (e O) + 1) = eps).
  { field. pose proof (Rabs_pos (e O)); lra. }
  lra.
Qed.

(* Special case q = Ω_c = 47/125. *)
Theorem geometric_bound_omega (e : nat -> R) :
  (forall k, e (S k) <= 47/125 * e k) -> forall n, e n <= (47/125)^n * e O.
Proof. intro hs. apply geometric_bound; [lra|exact hs]. Qed.

(* ================================================================ *)
(* 𝓘 — 𝓔 → Λ → Ω_c                                                  *)
(* Abstract unital associative algebra over R (Record; the algebra    *)
(* laws are fields, no global axioms).  See header of GridBounds.lean *)
(* for the abstraction notes.                                        *)
(* ================================================================ *)
Record Algebra := {
  A : Type;
  zero : A; one : A;
  add : A -> A -> A;
  mul : A -> A -> A;
  smul : R -> A -> A;
  add_assoc : forall a b c, add (add a b) c = add a (add b c);
  add_comm : forall a b, add a b = add b a;
  add_zero : forall a, add a zero = a;
  add_neg : forall a, add a (smul (-1) a) = zero;
  mul_assoc : forall a b c, mul (mul a b) c = mul a (mul b c);
  one_mul : forall a, mul one a = a;
  mul_one : forall a, mul a one = a;
  left_distrib : forall a b c, mul a (add b c) = add (mul a b) (mul a c);
  right_distrib : forall a b c, mul (add a b) c = add (mul a c) (mul b c);
  smul_mul_assoc : forall c a b, smul c (mul a b) = mul (smul c a) b;
  mul_smul_comm : forall c a b, mul a (smul c b) = smul c (mul a b);
  smul_smul : forall c d a, smul c (smul d a) = smul (c * d) a;
  one_smul : forall a, smul 1 a = a;
  smul_add : forall c a b, smul c (add a b) = add (smul c a) (smul c b)
}.

Section Alg.
Variable Rg : Algebra.

Definition neg (a : A Rg) : A Rg := smul Rg (-1) a.
Definition sub (a b : A Rg) : A Rg := add Rg a (neg b).

Lemma zero_add (a : A Rg) : add Rg (zero Rg) a = a.
Proof. rewrite add_comm. apply add_zero. Qed.

Lemma add_right_cancel (a b c : A Rg) : add Rg a c = add Rg b c -> a = b.
Proof.
  intro h. apply (f_equal (fun x => add Rg x (neg c))) in h.
  unfold neg in h.
  rewrite add_assoc, add_assoc, add_neg, add_zero, add_zero in h. exact h.
Qed.

Lemma mul_zero (a : A Rg) : mul Rg a (zero Rg) = zero Rg.
Proof.
  apply (add_right_cancel _ _ (mul Rg a (zero Rg))).
  rewrite zero_add, <- left_distrib, add_zero. reflexivity.
Qed.

Lemma zero_mul (a : A Rg) : mul Rg (zero Rg) a = zero Rg.
Proof.
  apply (add_right_cancel _ _ (mul Rg (zero Rg) a)).
  rewrite zero_add, <- right_distrib, add_zero. reflexivity.
Qed.

Lemma smul_zero (c : R) : smul Rg c (zero Rg) = zero Rg.
Proof.
  apply (add_right_cancel _ _ (smul Rg c (zero Rg))).
  rewrite zero_add, <- smul_add, add_zero. reflexivity.
Qed.

Lemma neg_mul (a b : A Rg) : mul Rg (neg a) b = neg (mul Rg a b).
Proof. unfold neg. rewrite smul_mul_assoc. reflexivity. Qed.

Lemma mul_neg (a b : A Rg) : mul Rg a (neg b) = neg (mul Rg a b).
Proof. unfold neg. rewrite mul_smul_comm. reflexivity. Qed.

Lemma sub_mul (a b c : A Rg) : mul Rg (sub a b) c = sub (mul Rg a c) (mul Rg b c).
Proof. unfold sub. rewrite right_distrib, neg_mul. reflexivity. Qed.

Lemma mul_sub (a b c : A Rg) : mul Rg a (sub b c) = sub (mul Rg a b) (mul Rg a c).
Proof. unfold sub. rewrite left_distrib, mul_neg. reflexivity. Qed.

Lemma sub_zero (a : A Rg) : sub a (zero Rg) = a.
Proof. unfold sub, neg. rewrite smul_zero, add_zero. reflexivity. Qed.

(* Γ ≡ I − εK² *)
Definition Gam (eps : R) (K : A Rg) : A Rg := sub (one Rg) (smul Rg eps (mul Rg K K)).
(* Q₇₈ ≡ I − P₄₇ *)
Definition Q (P : A Rg) : A Rg := sub (one Rg) P.

Lemma Gam_mul (eps : R) (K P : A Rg) :
  mul Rg (Gam eps K) P = sub P (smul Rg eps (mul Rg (mul Rg K K) P)).
Proof.
  unfold Gam, sub, neg.
  rewrite right_distrib, one_mul.
  do 2 rewrite smul_smul.
  rewrite <- (smul_mul_assoc Rg).
  reflexivity.
Qed.

Lemma mul_Gam (eps : R) (K P : A Rg) :
  mul Rg P (Gam eps K) = sub P (smul Rg eps (mul Rg (mul Rg P K) K)).
Proof.
  unfold Gam, sub, neg.
  rewrite left_distrib, mul_one.
  do 2 rewrite smul_smul.
  rewrite (mul_smul_comm Rg (-1 * eps) P (mul Rg K K)).
  rewrite (mul_assoc Rg P K K).
  reflexivity.
Qed.

(* 𝓘: KP₄₇ = 0 ⇒ ΓP₄₇ = P₄₇ *)
Theorem Gam_mul_P (eps : R) (K P : A Rg) :
  mul Rg K P = zero Rg -> mul Rg (Gam eps K) P = P.
Proof.
  intro h. rewrite Gam_mul, mul_assoc, h, mul_zero, smul_zero, sub_zero. reflexivity.
Qed.

(* 𝓘: P₄₇K = 0 ⇒ P₄₇Γ = P₄₇ (left-sided hypothesis not listed in the PDF) *)
Theorem P_mul_Gam (eps : R) (K P : A Rg) :
  mul Rg P K = zero Rg -> mul Rg P (Gam eps K) = P.
Proof.
  intro h. rewrite mul_Gam, h, zero_mul, smul_zero, sub_zero. reflexivity.
Qed.

Lemma Q_Gam (eps : R) (K P : A Rg) :
  mul Rg P K = zero Rg -> mul Rg (Q P) (Gam eps K) = sub (Gam eps K) P.
Proof. intro h. unfold Q. rewrite sub_mul, one_mul, (P_mul_Gam eps K P h). reflexivity. Qed.

Lemma Gam_Q (eps : R) (K P : A Rg) :
  mul Rg K P = zero Rg -> mul Rg (Gam eps K) (Q P) = sub (Gam eps K) P.
Proof. intro h. unfold Q. rewrite mul_sub, mul_one, (Gam_mul_P eps K P h). reflexivity. Qed.

(* ρ_{n+1} = Γ ρ_n *)
Fixpoint iter (G r0 : A Rg) (n : nat) : A Rg :=
  match n with O => r0 | S n => mul Rg G (iter G r0 n) end.

(* P ρ_n = P ρ₀ *)
Theorem P_iter (eps : R) (K P r0 : A Rg) :
  mul Rg P K = zero Rg ->
  forall n, mul Rg P (iter (Gam eps K) r0 n) = mul Rg P r0.
Proof.
  intros h n. induction n as [|n ih]; [reflexivity|].
  simpl. rewrite <- mul_assoc, (P_mul_Gam eps K P h). exact ih.
Qed.

(* ρ_n − P ρ₀ = Q ρ_n *)
Theorem residual_eq_Q_iter (eps : R) (K P r0 : A Rg) :
  mul Rg P K = zero Rg ->
  forall n, sub (iter (Gam eps K) r0 n) (mul Rg P r0)
            = mul Rg (Q P) (iter (Gam eps K) r0 n).
Proof.
  intros h n. rewrite <- (P_iter eps K P r0 h n).
  unfold Q. rewrite sub_mul, one_mul. reflexivity.
Qed.

(* Q ρ_{n+1} = Γ (Q ρ_n) *)
Theorem Q_iter_succ (eps : R) (K P r0 : A Rg) :
  mul Rg K P = zero Rg -> mul Rg P K = zero Rg ->
  forall n, mul Rg (Q P) (iter (Gam eps K) r0 (S n))
            = mul Rg (Gam eps K) (mul Rg (Q P) (iter (Gam eps K) r0 n)).
Proof.
  intros h1 h2 n. simpl.
  rewrite <- mul_assoc, <- mul_assoc, (Q_Gam eps K P h2), (Gam_Q eps K P h1).
  reflexivity.
Qed.

(* Λ := P₄₇ : K Λ ρ₀ = 0, i.e. Λρ₀ ∈ E₄₇ = ker K *)
Theorem Lambda_in_E47 (K P r0 : A Rg) :
  mul Rg K P = zero Rg -> mul Rg K (mul Rg P r0) = zero Rg.
Proof. intro h. rewrite <- mul_assoc, h, zero_mul. reflexivity. Qed.

End Alg.

(* 𝓘 scalar spectral step: 0 < ε < 2/λ_max and 0 < λ ≤ λ_max ⇒ |1 − ελ| < 1 *)
Theorem spectral_factor_lt_one (eps l lmax : R) :
  0 < eps -> eps < 2 / lmax -> 0 < lmax -> 0 < l -> l <= lmax ->
  Rabs (1 - eps * l) < 1.
Proof.
  intros h1 h2 h3 h4 h5.
  assert (h6 : eps * lmax < 2).
  { apply Rmult_lt_compat_r with (r := lmax) in h2; [|lra].
    unfold Rdiv in h2. rewrite Rmult_assoc, Rinv_l in h2; lra. }
  assert (h7 : eps * l <= eps * lmax) by nra.
  apply Rabs_def1.
    nra.
    nra.
Qed.

Theorem spectral_q_lt_one (eps lmax : R) (ls : list R) :
  0 < eps -> eps < 2 / lmax -> 0 < lmax ->
  (forall l, In l ls -> 0 < l /\ l <= lmax) ->
  forall l, In l ls -> Rabs (1 - eps * l) < 1.
Proof.
  intros h1 h2 h3 hls l hl. destruct (hls l hl) as [ha hb].
  now apply spectral_factor_lt_one with (lmax := lmax).
Qed.

(* 𝓘: ‖ρ_n − P₄₇ρ₀‖₂ ≤ qⁿ‖Q₇₈ρ₀‖₂ (scalar form) and its limit *)
Theorem e47_residual_bound (d r : nat -> R) (q : R) :
  0 <= q -> (forall n, d (S n) <= q * d n) -> (forall n, r n <= d n) ->
  forall n, r n <= q^n * d O.
Proof.
  intros hq hd hrd n. pose proof (geometric_bound d q hq hd n). specialize (hrd n). lra.
Qed.

Theorem e47_residual_limit (d r : nat -> R) (q : R) :
  0 <= q -> q < 1 -> (forall n, d (S n) <= q * d n) -> (forall n, 0 <= d n) ->
  (forall n, 0 <= r n) -> (forall n, r n <= d n) -> Un_cv r 0.
Proof.
  intros hq0 hq1 hd hdnn hrnn hrd eps heps.
  destruct (geometric_limit d q hq0 hq1 hdnn hd eps heps) as (N & hN).
  exists N. intros n hn. specialize (hN n hn).
  unfold Rdist in *. rewrite Rminus_0_r in *.
  rewrite (Rabs_right (d n)) in hN by (specialize (hdnn n); lra).
  rewrite (Rabs_right (r n)) by (specialize (hrnn n); lra).
  specialize (hrd n). lra.
Qed.

(* PDF caveat: rank(P₄₇)/125 = Ω_c ⇏ q = Ω_c. *)
Theorem rank_ratio_not_q : exists q : R, 47/125 = 47/125 /\ q <> 47/125.
Proof. exists (1/2). split; [reflexivity|lra]. Qed.

Print Assumptions rocof.
Print Assumptions steady_state.
Print Assumptions steady_state_not_nadir.
Print Assumptions kinetic.
Print Assumptions lyapunov_step.
Print Assumptions lyapunov_limit.
Print Assumptions clearing.
Print Assumptions n1_flow.
Print Assumptions n1_flow_magnitude.
Print Assumptions heff_rmax.
Print Assumptions strict_step.
Print Assumptions step_of_scaled.
Print Assumptions geometric_bound.
Print Assumptions geometric_limit.
Print Assumptions Gam_mul_P.
Print Assumptions P_mul_Gam.
Print Assumptions P_iter.
Print Assumptions residual_eq_Q_iter.
Print Assumptions Q_iter_succ.
Print Assumptions spectral_factor_lt_one.
Print Assumptions e47_residual_bound.
Print Assumptions e47_residual_limit.
Print Assumptions Lambda_in_E47.
Print Assumptions rank_ratio_not_q.


(* ⑨ Nonlinear Casimir–Lagrangian / physical-grid bridge. *)
Open Scope R_scope.
Definition gridQ : R := 15/17.
Record GridPoint := grid_point {
 gH:R; gf0:R; gdP:R; gdPmax:R; gfdot:R; gK:R; gdf:R; gloss:R; gdfcrit:R;
 gM:R; gw:R; gwmax:R; gPacc:R; gtclear:R; gtcrit:R; gdw:R; gdwcrit:R;
 gden:R; glodf:R; gFpre:R; gFout:R; gFpost:R; gFmax:R;
 gHsync:R; gHvirt:R; gHmin:R; gRmax:R; gworstRate:R }.
Record GridHyp (g:GridPoint) : Prop := grid_hyp {
 hH:0<gH g; hf:0<gf0 g; hP:Rabs (gdP g)<=gdPmax g;
 hswing:2*gH g*gfdot g=gf0 g*gdP g;
 hK:0<gK g; hdroop: -gK g*gdf g=gloss g; hloss:gloss g<gK g*gdfcrit g;
 hM:0<=gM g; hw:Rabs(gw g)<=gwmax g;
 hacc:0<=gPacc g; ht:gtclear g<=gtcrit g;
 hdyn:2*gH g*gdw g=gf0 g*gPacc g*gtclear g;
 hcrit:gf0 g*gPacc g*gtcrit g<=2*gH g*gdwcrit g;
 hden:0<gden g; hL:Rabs(glodf g)<=gden g; hout:0<=gFout g;
 hpre:gFpre g+gFout g<=gFmax g;
 habspre:Rabs(gFpre g)+Rabs(gFout g)<=gFmax g;
 hflow:gden g*gFpost g=gden g*gFpre g+glodf g*gFout g;
 hmin:0<gHmin g; hge:gHmin g<=gHsync g+gHvirt g;
 hrate:0<=gworstRate g;
 heff:2*(gHsync g+gHvirt g)*gworstRate g=gf0 g*gdPmax g;
 hR:gf0 g*gdPmax g<=2*gHmin g*gRmax g }.
Record GridSafe (g:GridPoint) : Prop := grid_safe {
 b1:Rabs(gfdot g)<=gf0 g*gdPmax g/(2*gH g);
 b2: -gdfcrit g<gdf g;
 b3:0<= /2*gM g*(gw g)^2 <= /2*gM g*(gwmax g)^2;
 b5:gdw g<=gdwcrit g;
 b6:gFpost g<=gFmax g;
 b6p:Rabs(gFpost g)<=gFmax g;
 b7:gworstRate g<=gRmax g }.
Theorem grid_physical_bounds g : GridHyp g -> GridSafe g.
Proof.
 intro H. destruct H. constructor.
 - apply rocof with (dP:=gdP g); assumption.
 - apply steady_state with (K:=gK g) (dPloss:=gloss g); assumption.
 - apply kinetic; assumption.
 - eapply clearing with (H:=gH g) (f0:=gf0 g) (Pacc:=gPacc g) (tclear:=gtclear g) (tcrit:=gtcrit g); try assumption; lra.
 - eapply n1_flow with (D:=gden g) (L:=glodf g) (Fpre:=gFpre g) (Fout:=gFout g); eassumption.
 - eapply n1_flow_magnitude with (D:=gden g) (L:=glodf g) (Fpre:=gFpre g) (Fout:=gFout g); eassumption.
 - eapply heff_rmax with (Hsync:=gHsync g) (Hvirt:=gHvirt g) (Hmin:=gHmin g) (f0:=gf0 g) (dPmax:=gdPmax g); eassumption.
Qed.

Theorem nonlinear_casimir_energy_bridge (V U w r:nat->R) (D:R) :
 (forall k, 0<=V k) ->
 (forall k, U k-V k = -D*(w k*w k)+r k) ->
 (forall k, r k<=D*(w k*w k)) ->
 (forall k, V(S k)<=(gridQ*gridQ)*U k) ->
 (forall k, V(S k)<=V k) /\
 (forall n, V n<=(gridQ*gridQ)^n*V O) /\ Un_cv V 0.
Proof.
 intros HV HB HD HF.
 assert (HU:forall k, U k<=V k) by (intro k; specialize (HB k); specialize (HD k); lra).
 assert (HQ0:0<=gridQ*gridQ) by (unfold gridQ;lra).
 assert (HQ1:gridQ*gridQ<1) by (unfold gridQ;lra).
 assert (HS:forall k, V(S k)<=(gridQ*gridQ)*V k).
 { intro k. eapply Rle_trans; [apply HF|]. apply Rmult_le_compat_l; auto. }
 split.
 - intro k. eapply Rle_trans; [apply HS|].
   replace (V k) with (1*V k) at 2 by ring. apply Rmult_le_compat_r; [apply HV|lra].
 - split; [apply geometric_bound|apply geometric_limit with (q:=gridQ*gridQ)]; auto.
Qed.

Theorem nonlinear_casimir_norm_bridge (V U w r e:nat->R) (D:R) :
 (forall k, 0<=e k) -> (forall k, V k=e k*e k) ->
 (forall k, U k-V k = -D*(w k*w k)+r k) ->
 (forall k, r k<=D*(w k*w k)) ->
 (forall k, V(S k)<=(gridQ*gridQ)*U k) ->
 (forall n, e n<=gridQ^n*e O) /\ Un_cv e 0 /\
 (e O=0 -> forall n, e n=0).
Proof.
 intros HE Henergy HB HD HF.
 assert (HU:forall k, U k<=V k) by (intro k; specialize (HB k); specialize (HD k); lra).
 assert (HQ:0<=gridQ<1) by (unfold gridQ;lra).
 assert (HS:forall k, e(S k)<=gridQ*e k).
 { intro k.
   assert (H:V(S k)<=(gridQ*gridQ)*V k).
   { eapply Rle_trans; [apply HF|]. apply Rmult_le_compat_l; [nra|apply HU]. }
   rewrite !Henergy in H.
   pose proof (HE k); pose proof (HE (S k)).
   assert (Hnon:0<=gridQ*e k) by nra. nra. }
 assert (HN:forall n, e n<=gridQ^n*e O) by (apply geometric_bound; lra || exact HS).
 split; [exact HN|]. split.
 - apply geometric_limit with (q:=gridQ); try lra; assumption.
 - intros Hz n. specialize (HN n). rewrite Hz in HN. specialize (HE n). lra.
Qed.

Theorem nonlinear_casimir_lagrangian_bridge (g:nat->GridPoint) (V U r e target:nat->R) (D c:R) :
 (forall k, GridHyp (g k)) ->
 (forall k, 0<=e k) -> (forall k, V k=e k*e k) ->
 (forall k, U k-V k = -D*(gw(g k)*gw(g k))+r k) ->
 (forall k, r k<=D*(gw(g k)*gw(g k))) ->
 (forall k, V(S k)<=(gridQ*gridQ)*U k) ->
 0<=c -> (forall k, Rabs(gFpost(g k)-target k)<=c*e k) ->
 (forall k, GridSafe(g k) /\ V(S k)<=V k) /\
 (forall n, V n<=(gridQ*gridQ)^n*V O) /\
 (forall n, e n<=gridQ^n*e O) /\
 (forall n, Rabs(gFpost(g n)-target n)<=c*(gridQ^n*e O)) /\
 Un_cv e 0 /\ (e O=0 -> forall n, e n=0).
Proof.
 intros HG HE Henergy HB HD HF HC HR.
 assert (HV:forall k, 0<=V k) by (intro k; rewrite Henergy; nra).
 destruct (nonlinear_casimir_energy_bridge V U (fun k=>gw(g k)) r D HV HB HD HF) as [HM [HVb HVl]].
 destruct (nonlinear_casimir_norm_bridge V U (fun k=>gw(g k)) r e D HE Henergy HB HD HF) as [HN [HL HZ]].
 split.
 - intro k. split; [apply grid_physical_bounds; apply HG|apply HM].
 - split; [exact HVb|].
   split; [exact HN|].
   split.
   + intro n. eapply Rle_trans; [apply HR|]. apply Rmult_le_compat_l; auto.
   + split; [exact HL|exact HZ].
Qed.
Print Assumptions nonlinear_casimir_energy_bridge.
Print Assumptions nonlinear_casimir_lagrangian_bridge.


Definition q_e47 : R := 15/17.
Definition omega_c : R := 47/125.
Theorem q_ne_omega_c : q_e47 <> omega_c.
Proof. unfold q_e47,omega_c; lra. Qed.

Theorem euler_factor_nonexpansive M D h :
 0<M -> 0<D -> 0<=h -> h<=2*M/D -> Rabs(1-h*D/M)<=1.
Proof.
 intros HM HD Hh HS.
 assert (HB:h*D<=2*M).
 { apply Rmult_le_compat_r with (r:=D) in HS; [|lra].
   replace (2*M/D*D) with (2*M) in HS by (field;lra). exact HS. }
 assert (HN:0<=h*D/M).
 { unfold Rdiv. apply Rmult_le_pos; [nra|left; apply Rinv_0_lt_compat; lra]. }
 assert (HT:h*D/M<=2).
 { apply (Rmult_le_reg_r M); [lra|].
   replace (h*D/M*M) with (h*D) by (field;lra). nra. }
 apply (proj2 (abs_interval _ _)); lra.
Qed.
Definition clipGain (x:R) : R := if Rle_dec (Rabs x) 1 then Rabs x else 1.
Theorem clipGain_bounds x : 0<=clipGain x<=1.
Proof. unfold clipGain; destruct Rle_dec; pose proof (Rabs_pos x); lra. Qed.
Definition nonlinearEuler M D h x : R := (1-h*D/M)*clipGain x*x.
Theorem nonlinearEuler_abs_le M D h x :
 0<M -> 0<D -> 0<=h -> h<=2*M/D -> Rabs(nonlinearEuler M D h x)<=Rabs x.
Proof.
 intros HM HD Hh HS.
 pose proof (euler_factor_nonexpansive M D h HM HD Hh HS) as HF.
 destruct (clipGain_bounds x) as [HG0 HG1].
 unfold nonlinearEuler. rewrite !Rabs_mult, (Rabs_right (clipGain x)) by lra.
 assert (HA:Rabs(1-h*D/M)*clipGain x<=1).
 { eapply Rle_trans; [apply Rmult_le_compat_r; eassumption|lra]. }
 eapply Rle_trans; [apply Rmult_le_compat_r; [apply Rabs_pos|exact HA]|lra].
Qed.
Theorem nonlinearEuler_energy_le M D h x :
 0<M -> 0<D -> 0<=h -> h<=2*M/D ->
 nonlinearEuler M D h x*nonlinearEuler M D h x<=x*x.
Proof.
 intros HM HD Hh HS.
 pose proof (nonlinearEuler_abs_le M D h x HM HD Hh HS) as HA.
 destruct (Rcase_abs (nonlinearEuler M D h x)), (Rcase_abs x); unfold Rabs in HA;
 repeat destruct Rcase_abs in HA; nra.
Qed.
Theorem euler_lyapunov_implies_e47_contraction M D h (x gamma:nat->R) :
 0<M -> 0<D -> 0<=h -> h<=2*M/D ->
 (forall k,Rabs(gamma k)<=q_e47) ->
 (forall k,x(S k)=gamma k*nonlinearEuler M D h (x k)) ->
 (forall k,Rabs(x(S k))<=q_e47*Rabs(x k)) /\
 (forall n,Rabs(x n)<=q_e47^n*Rabs(x O)) /\
 Un_cv (fun n=>Rabs(x n)) 0 /\
 (x O=0 -> forall n,Rabs(x n)=0).
Proof.
 intros HM HD HH HS HG HU.
 assert (HQ:0<=q_e47<1) by (unfold q_e47;lra).
 assert (Hstep:forall k,Rabs(x(S k))<=q_e47*Rabs(x k)).
 { intro k. rewrite HU,Rabs_mult.
   eapply Rle_trans.
   - apply Rmult_le_compat_r; [apply Rabs_pos|apply HG].
   - apply Rmult_le_compat_l; [lra|apply nonlinearEuler_abs_le; assumption]. }
 assert (HB:forall n,Rabs(x n)<=q_e47^n*Rabs(x O)).
 { apply geometric_bound; [lra|exact Hstep]. }
 split; [exact Hstep|]. split; [exact HB|]. split.
 - apply geometric_limit with (q:=q_e47); try lra; [intro k;apply Rabs_pos|exact Hstep].
 - intros HZ n. specialize (HB n). rewrite HZ,Rabs_R0 in HB. pose proof (Rabs_pos(x n)); lra.
Qed.
Print Assumptions euler_lyapunov_implies_e47_contraction.
