import Init.Grind.Lemmas

namespace Lean.Grind

theorem Bool.lhs_or_eq_of_eq_false_right {a b : Bool} (h : b = false) : (a || b) = a := by simp [h]

end Lean.Grind
