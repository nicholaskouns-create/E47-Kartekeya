From Coq Require Import ZArith List Bool.
Import ListNotations.
Open Scope Z_scope.
Module SU3E47.
Definition Mat := list Z.
Definition rng := seq 0 3.
Definition zero : Mat := repeat 0 9.
Definition scale (a:Z)(x:Mat) := map (Z.mul a) x.
Definition add (x y:Mat) := map (fun p => fst p + snd p) (combine x y).
Definition mul (a b:Mat) : Mat := flat_map (fun i => map (fun j =>
 fold_left (fun z k => z + nth (3*i+k)%nat a 0 * nth (3*k+j)%nat b 0) rng 0) rng) rng.
Definition br (a b:Mat) := add (mul a b) (scale (-1) (mul b a)).
Definition H : Mat := [2;0;0;0;0;0;0;0;(-2)].
Definition E : Mat := [0;2;0;0;0;1;0;0;0].
Definition F : Mat := [0;0;0;1;0;0;0;2;0].
Definition B : list Mat := [[0;0;1;0;0;0;0;0;0];[0;(-2);0;0;0;1;0;0;0];[1;0;0;0;(-2);0;0;0;1];[0;0;0;1;0;0;0;(-2);0];[0;0;0;0;0;0;1;0;0]].
Definition R : list Mat := [[0;0;0;0;0;(-1);0;1;0];[0;0;1;0;0;0;(-1);0;0];[0;(-1);0;1;0;0;0;0;0]].
Definition S : list Mat := [[0;1;0;1;0;0;0;0;0];[0;0;1;0;0;0;1;0;0];[0;0;0;0;0;1;0;1;0];[1;0;0;0;(-1);0;0;0;0];[1;0;0;0;1;0;0;0;(-2)]].
Definition leftInv : list Mat := [[12;0;0;0;6;0;0;0];[0;6;0;0;0;12;0;0];[0;0;0;12;0;0;0;6];[0;0;24;0;0;0;0;0];[0;(-6);0;0;0;12;0;0];[0;0;0;0;(-12);0;0;0];[0;0;0;12;0;0;0;(-6)];[0;0;0;0;0;0;24;0]].
Definition basis : list Mat := [H;E;F] ++ B.
Definition dot (x y:Mat) := fold_left (fun z p => z + fst p * snd p) (combine x y) 0.
Definition meq (x y:Mat) := if list_eq_dec Z.eq_dec x y then true else false.
Definition checkBasis := forallb (fun i => forallb (fun j =>
 Z.eqb (dot (nth i leftInv []) (nth j basis [])) (if Nat.eqb i j then 24 else 0)) (seq 0 8)) (seq 0 8).
Definition checkSpin2 := forallb (fun j =>
 let b := nth j B [] in
 meq (br H b) (scale (4-2*Z.of_nat j) b) &&
 meq (br E b) (if Nat.eqb j 0 then zero else scale (5-Z.of_nat j) (nth (j-1)%nat B [])) &&
 meq (br F b) (if Nat.eqb j 4 then zero else scale (Z.of_nat (j+1)%nat) (nth (j+1)%nat B []))) (seq 0 5).
Definition compactCas (x:Mat) := scale (-1) (fold_left (fun acc r => add acc (br r (br r x))) R zero).
Definition trace (x:Mat) := nth 0 x 0 + nth 4 x 0 + nth 8 x 0.
Theorem principal_sl2 : br H E = scale 2 E /\ br H F = scale (-2) F /\ br E F = H.
Proof. vm_compute. repeat split. Qed.
Theorem compact_so3 : br (nth 0 R []) (nth 1 R []) = nth 2 R [] /\ br (nth 1 R []) (nth 2 R []) = nth 0 R [] /\ br (nth 2 R []) (nth 0 R []) = nth 1 R [].
Proof. vm_compute. repeat split. Qed.
Theorem trace_free_basis : forallb (fun x => Z.eqb (trace x) 0) basis = true.
Proof. vm_compute. reflexivity. Qed.
Theorem independent_basis_certificate : checkBasis = true.
Proof. vm_compute. reflexivity. Qed.
Theorem spin2_intertwiner : checkSpin2 = true.
Proof. vm_compute. reflexivity. Qed.
Theorem compact_adjoint_casimir : forallb (fun x => meq (compactCas x) (scale 2 x)) R = true /\ forallb (fun x => meq (compactCas x) (scale 6 x)) S = true.
Proof. vm_compute. split; reflexivity. Qed.
Definition weights (m:nat) := length (filter (fun n => Nat.eqb (n/25+n/5 mod 5+n mod 5)%nat m) (seq 0 125)).
Definition mult (j:nat) := (weights (6-j) - if Nat.eqb j 6 then 0 else weights (5-j))%nat.
Definition census := map (fun j => (mult j * (2*j+1))%nat) (seq 0 7).
Theorem tensor_census : census = [1%nat;9%nat;25%nat;28%nat;27%nat;22%nat;13%nat].
Proof. vm_compute. reflexivity. Qed.
Theorem rank47 : (mult 2 * 5 + mult 5 * 11 = 47)%nat.
Proof. vm_compute. reflexivity. Qed.
Theorem rank78 : (125 - (mult 2 * 5 + mult 5 * 11) = 78)%nat.
Proof. vm_compute. reflexivity. Qed.
Definition ksq (j:Z) := let c := j*(j+1) in (c-6)*(c-30)*(c-6)*(c-30).
Theorem exact_spectrum : map ksq [0;1;2;3;4;5;6] = [32400;12544;0;11664;19600;0;186624].
Proof. vm_compute. reflexivity. Qed.
Theorem minimax_balance : 99144*2 = 11664+186624 /\ 17*(99144-11664)=15*99144 /\ 17*(99144-186624)= -15*99144.
Proof. vm_compute. repeat split. Qed.
Print Assumptions principal_sl2.
Print Assumptions independent_basis_certificate.
Print Assumptions spin2_intertwiner.
Print Assumptions compact_adjoint_casimir.
Print Assumptions tensor_census.
Print Assumptions minimax_balance.
End SU3E47.
