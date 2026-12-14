import Mathlib.FieldTheory.PurelyInseparable.AdjoinPthRoots

variable (k : Type*) [Field k]
variable {k} (p : ℕ) [ExpChar k p]

theorem AdjoinPthRoots.lhs_root_pow (x : k) :
    (AdjoinPthRoots.root k x) ^ p = algebraMap k (AdjoinPthRoots k) x := by
  rw [← ringExpChar.eq k p]
  rfl

