From Coq Require Import ZArith List Bool Reals Lra.
Require Import ConcreteE47.
Import ListNotations.
Open Scope Z_scope.
Module CohomologyE47.
Definition Entry := (nat*nat*Z)%type.
Definition Op := (nat*nat*nat*Z)%type.
Definition act (j op i:nat) : list (nat*Z) :=
 if Nat.eqb op 0 then [(i,2*(Z.of_nat j-Z.of_nat i))]
 else if Nat.eqb op 1 then (if Nat.ltb 0 i then [((i-1)%nat,Z.of_nat (2*j-i+1))] else [])
 else if Nat.eqb op 2 then (if Nat.ltb i (2*j) then [((i+1)%nat,Z.of_nat (i+1))] else [])
 else [(i,1)].
Definition d (p:nat) : list Op :=
 if Nat.eqb p 0 then [(0%nat,0%nat,0%nat,1);(1%nat,0%nat,1%nat,1);(2%nat,0%nat,2%nat,1)]
 else if Nat.eqb p 1 then [(0%nat,0%nat,1%nat,-1);(0%nat,1%nat,0%nat,1);(0%nat,1%nat,3%nat,-2);(1%nat,0%nat,2%nat,-1);(1%nat,2%nat,0%nat,1);(1%nat,2%nat,3%nat,2);(2%nat,0%nat,3%nat,-1);(2%nat,1%nat,2%nat,-1);(2%nat,2%nat,1%nat,1)]
 else if Nat.eqb p 2 then [(0%nat,0%nat,2%nat,1);(0%nat,1%nat,1%nat,-1);(0%nat,2%nat,0%nat,1)] else [].
Definition hom (p:nat) : list Op :=
 if Nat.eqb p 1 then [(0%nat,0%nat,0%nat,1);(0%nat,1%nat,2%nat,2);(0%nat,2%nat,1%nat,2)]
 else if Nat.eqb p 2 then [(0%nat,0%nat,2%nat,-2);(0%nat,1%nat,1%nat,-2);(1%nat,0%nat,0%nat,1);(1%nat,2%nat,1%nat,-2);(2%nat,1%nat,0%nat,1);(2%nat,2%nat,2%nat,2)]
 else if Nat.eqb p 3 then [(0%nat,0%nat,1%nat,2);(1%nat,0%nat,2%nat,-2);(2%nat,0%nat,0%nat,1)] else [].
Definition applyOp (j:nat) (ops:list Op) (xs:list Entry) : list Entry :=
 flat_map (fun x => let '(b,i,c):=x in flat_map (fun o => let '(out,src,g,a):=o in
 if Nat.eqb b src then map (fun kv => (out,fst kv,c*a*snd kv)) (act j g i) else []) ops) xs.
Definition coeff (b i:nat) (xs:list Entry) : Z :=
 fold_left (fun z x => let '(c,k,v):=x in z + if Nat.eqb b c && Nat.eqb i k then v else 0) xs 0.
Definition blocks (p:nat) : nat := if Nat.eqb p 0 || Nat.eqb p 3 then 1 else 3.
Definition checkZero (j p:nat) (xs:list Entry) : bool :=
 forallb (fun b => forallb (fun i => Z.eqb (coeff b i xs) 0) (seq 0 (2*j+1))) (seq 0 (blocks p)).
Definition checkD (j p:nat) : bool :=
 forallb (fun b => forallb (fun i => checkZero j (p+2) (applyOp j (d (p+1)) (applyOp j (d p) [(b,i,1)]))) (seq 0 (2*j+1))) (seq 0 (blocks p)).
Definition checkHom (j p:nat) : bool :=
 forallb (fun b => forallb (fun i =>
 let x := [(b,i,1)] in
 let a := (if Nat.eqb p 0 then [] else applyOp j (d (p-1)%nat) (applyOp j (hom p) x)) ++
 (if Nat.eqb p 3 then [] else applyOp j (hom (p+1)) (applyOp j (d p) x)) in
 forallb (fun c => forallb (fun k => Z.eqb (coeff c k a) (if Nat.eqb b c && Nat.eqb i k then Z.of_nat (4*j*(j+1)) else 0)) (seq 0 (2*j+1))) (seq 0 (blocks p))) (seq 0 (2*j+1))) (seq 0 (blocks p)).
Definition checkSector (j:nat) := forallb (checkD j) (seq 0 2) && forallb (checkHom j) (seq 0 4).
Theorem sector0 : checkSector 0%nat = true. Proof. vm_compute. reflexivity. Qed.
Theorem sector1 : checkSector 1%nat = true. Proof. vm_compute. reflexivity. Qed.
Theorem sector2 : checkSector 2%nat = true. Proof. vm_compute. reflexivity. Qed.
Theorem sector3 : checkSector 3%nat = true. Proof. vm_compute. reflexivity. Qed.
Theorem sector4 : checkSector 4%nat = true. Proof. vm_compute. reflexivity. Qed.
Theorem sector5 : checkSector 5%nat = true. Proof. vm_compute. reflexivity. Qed.
Theorem sector6 : checkSector 6%nat = true. Proof. vm_compute. reflexivity. Qed.
Theorem sector7 : checkSector 7%nat = true. Proof. vm_compute. reflexivity. Qed.
Theorem sector8 : checkSector 8%nat = true. Proof. vm_compute. reflexivity. Qed.
Theorem sector9 : checkSector 9%nat = true. Proof. vm_compute. reflexivity. Qed.
Theorem sector10 : checkSector 10%nat = true. Proof. vm_compute. reflexivity. Qed.
Definition weightCount (w:nat) := length (ConcreteE47.basis (6-w)).
Definition weylMult (j:nat) := (weightCount j - if Nat.eqb j 6 then 0 else weightCount (j+1))%nat.
Theorem weyl_census : map weylMult (seq 0 7) = [1%nat;3%nat;5%nat;4%nat;3%nat;2%nat;1%nat].
Proof. vm_compute. reflexivity. Qed.
Theorem weyl_concrete_match : map (fun j => (weylMult j*(2*j+1))%nat) (seq 0 7) = map ConcreteE47.multiplicity ConcreteE47.nodes.
Proof. vm_compute. reflexivity. Qed.
Definition endMult (j:nat) : nat := fold_left (fun n a =>
 (n + fold_left (fun m b => m + if Nat.leb a (b+j) && Nat.leb b (a+j) && Nat.leb j (a+b)
 then (if Nat.eqb a 2 then 5 else 2)*(if Nat.eqb b 2 then 5 else 2) else 0) [2%nat;5%nat] 0)%nat) [2%nat;5%nat] 0%nat.
Theorem end_census : map endMult (seq 0 11) = [29%nat;29%nat;29%nat;49%nat;49%nat;24%nat;24%nat;24%nat;4%nat;4%nat;4%nat].
Proof. vm_compute. reflexivity. Qed.
Theorem end_dimension : fold_left Nat.add (map (fun j => (endMult j*(2*j+1))%nat) (seq 0 11)) 0%nat = 2209%nat.
Proof. vm_compute. reflexivity. Qed.
Theorem commutant_dimension : endMult 0%nat = 29%nat.
Proof. vm_compute. reflexivity. Qed.
Open Scope R_scope.
Theorem closed_cochain_exact_coordinate (c x y:R) : c<>0 -> y=c*x -> (1/c)*y=x.
Proof. intros H ->. field; assumption. Qed.
Print Assumptions sector2.
Print Assumptions sector5.
Print Assumptions sector10.
Print Assumptions weyl_concrete_match.
Print Assumptions commutant_dimension.
End CohomologyE47.
