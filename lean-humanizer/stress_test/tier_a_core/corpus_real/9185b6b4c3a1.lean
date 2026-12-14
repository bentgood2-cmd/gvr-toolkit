import Init.Grind.Lemmas

namespace Lean.Grind

theorem lhs_beq_eq_false_of_diseq {α : Type u} {_ : BEq α} {_ : LawfulBEq α} {a b : α} (h : ¬ a = b) : (a == b) = false := by
  simp[*]

end Lean.Grind
