import Lean

namespace Brouncker

structure Frame where
  a : Int
  b : Int
  c : Int
  d : Int

def step (k : Int) (s : Frame) : Frame :=
  ⟨s.b, 2*s.b+k*k*s.a, s.d, 2*s.d+k*k*s.c⟩

def det (s : Frame) : Int := s.d*s.a-s.c*s.b

def frame : Nat → Frame
  | 0 => ⟨1,1,0,1⟩
  | n+1 => step (2*(n : Int)+1) (frame n)

def sign : Nat → Int
  | 0 => 1
  | n+1 => -sign n

theorem step_ratio (k : Int) (s : Frame) (h : s.b=k*s.a) :
    (step k s).b=(k+2)*(step k s).a := by
  simp only [step]
  rw [h]
  grind

theorem step_det (k : Int) (s : Frame) :
    det (step k s) = -(k*k)*det s := by
  simp only [step, det]
  grind

theorem invariant (n : Nat) :
    (frame n).b=(2*(n : Int)+1)*(frame n).a ∧
    det (frame n)=sign n*(frame n).a*(frame n).a := by
  induction n with
  | zero => decide
  | succ n ih =>
    rcases ih with ⟨hr, hd⟩
    have hh := step_ratio (2*(n : Int)+1) (frame n) hr
    have hh' := step_det (2*(n : Int)+1) (frame n)
    simp only [frame, sign, Nat.cast_succ]
    constructor
    · grind
    · rw [hh', hd]
      simp only [step]
      rw [hr]
      grind

theorem positive (n : Nat) : 0 < (frame n).a ∧ 0 < (frame n).b := by
  induction n with
  | zero => decide
  | succ n ih =>
    have ha : 0 < (frame (n+1)).a := ih.2
    have hk : 0 < 2*((n+1 : Nat) : Int)+1 := by omega
    exact ⟨ha, by
      rw [(invariant (n+1)).1]
      exact Int.mul_pos hk ha⟩

theorem telescoping (n : Nat) :
    (2*(n : Int)+1)*det (frame n) =
      sign n*(frame n).a*(frame n).b := by
  obtain ⟨hr,hd⟩ := invariant n
  rw [hr,hd]
  grind

-- Integer cross-multiplied rational Hadamard readout identity.
theorem quantum_readout (e o h s : Int) (hh : h=e+o) (hs : s=e-o) :
    (e+o)=h ∧ (e-o)=s ∧ (h+s)=2*e ∧ (h-s)=2*o := by
  omega

#print axioms step_ratio
#print axioms step_det
#print axioms invariant
#print axioms positive
#print axioms telescoping
#print axioms quantum_readout
end Brouncker
