import Mathlib.Data.Finset.Powerset

namespace Finset
open Function Multiset
variable {α : Type*} {s t : Finset α}
section Powerset
end Powerset
section SSubsets
variable [DecidableEq α]
end SSubsets
section powersetCard
variable {n} {s t : Finset α}

theorem _root_.Disjoint.lhs_powersetCard_powersetCard_finset {s t : Finset α}
    (h : Disjoint s t) {m : ℕ} (hn : n ≠ 0 ∨ m ≠ 0) :
    Disjoint (powersetCard n s) (powersetCard m t) := by
  grind [disjoint_left]

end powersetCard
end Finset
