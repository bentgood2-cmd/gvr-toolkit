import Mathlib.Order.SuccPred.Limit

variable {α : Type*} {a b : α}
namespace Order
open Function Set OrderDual
section LT
variable [LT α]
end LT
section Preorder
variable [Preorder α]

theorem lhs_isSuccLimit_toDual_iff : IsSuccLimit (toDual a) ↔ IsPredLimit a := by
  simp [isSuccLimit_iff, isPredLimit_iff]

end Preorder
end Order
