import Init.Data.Bool

namespace Bool

theorem lhs_and_eq_false_iff : ∀ {x y : Bool}, (x && y) = false ↔ x = false ∨ y = false := by decide

end Bool
