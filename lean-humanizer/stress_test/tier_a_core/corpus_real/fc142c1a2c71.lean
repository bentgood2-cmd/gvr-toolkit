import Init.Grind.Lemmas

namespace Lean.Grind

theorem lhs_beq_eq_true_of_eq {α : Type u} {_ : BEq α} {_ : LawfulBEq α} {a b : α} (h : a = b) : (a == b) = true := by
  simp[*]

end Lean.Grind
