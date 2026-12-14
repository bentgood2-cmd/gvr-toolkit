import Mathlib.Data.Multiset.Powerset

namespace Multiset
open List
variable {α : Type*}

theorem lhs_disjoint_powersetCard_of_ne {m n : ℕ} (h : m ≠ n) (s t : Multiset α) :
    Disjoint (powersetCard m s) (powersetCard n t) := by
  aesop (add simp [disjoint_left])

end Multiset
