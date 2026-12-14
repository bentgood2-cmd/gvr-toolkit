import Mathlib.Algebra.Order.Round

open Set
variable {F α β : Type*}
open Int
section round
section LinearOrderedRing
variable [Ring α] [LinearOrder α] [FloorRing α]
variable [IsStrictOrderedRing α]
end LinearOrderedRing
section LinearOrderedField
variable [Field α] [LinearOrder α] [IsStrictOrderedRing α] [FloorRing α]

theorem lhs_round_eq_zero_iff {x : α} : round x = 0 ↔ x ∈ Ico (-(1 / 2)) ((1 : α) / 2) := by
  simp [round_eq_iff]

end LinearOrderedField
end round
