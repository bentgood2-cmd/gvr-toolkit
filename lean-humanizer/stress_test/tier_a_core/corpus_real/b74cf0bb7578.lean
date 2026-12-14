import Init.Grind.Lemmas

namespace Lean.Grind

theorem lhs_eq_of_beq_eq_true {α : Type u} {_ : BEq α} {_ : LawfulBEq α} {a b : α} (h : (a == b) = true) : a = b := by
  simp [beq_iff_eq.mp h]

end Lean.Grind
