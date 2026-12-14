import Init.Grind.Ordered.Order

open Std
namespace Lean.Grind
namespace Preorder
variable {α : Type u} [LE α] [LT α] [LawfulOrderLT α]

theorem lhs_lt_irrefl (a : α) : ¬ (a < a) := by
  intro h
  simp [lt_iff_le_and_not_ge] at h

end Preorder
end Lean.Grind
