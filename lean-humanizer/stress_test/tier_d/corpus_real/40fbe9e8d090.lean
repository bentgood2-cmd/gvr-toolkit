import Mathlib.Data.Finset.Fold

namespace Finset
open Multiset
variable {α β γ : Type*}
section Fold
variable (op : β → β → β) [hc : Std.Commutative op] [ha : Std.Associative op]
local notation a " * " b => op a b
variable {op} {f : α → β} {b : β} {s : Finset α} {a : α}
section Order
variable [LinearOrder β] (c : β)

theorem lhs_fold_min_le : s.fold min b f ≤ c ↔ b ≤ c ∨ ∃ x ∈ s, f x ≤ c := by
  change _ ≥ _ ↔ _
  apply fold_op_rel_iff_or
  intro x y z
  change _ ≤ _ ↔ _
  exact min_le_iff

end Order
end Fold
end Finset
