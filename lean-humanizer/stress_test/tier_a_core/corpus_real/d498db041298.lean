import Init.Data.Bool

namespace Bool

theorem lhs_eq_false_imp_eq_true : ∀ {b : Bool}, (b = false → b = true) ↔ (b = true) := by decide

end Bool
