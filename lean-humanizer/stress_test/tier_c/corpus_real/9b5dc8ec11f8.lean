import Mathlib.GroupTheory.Perm.Fin

open Equiv
section CycleRange
open Equiv.Perm
namespace Fin
variable {n : ℕ} {i j : Fin n}
end Fin
end CycleRange
section cycleIcc
namespace Fin
variable {n : ℕ} {i j k : Fin n}

theorem cycleIcc.lhs_trans_right_one [NeZero n] (hjk : j ≤ k) :
    (cycleIcc i k) ∘ (cycleIcc k j) = cycleIcc i k := by
  simp [hjk]

end Fin
end cycleIcc
