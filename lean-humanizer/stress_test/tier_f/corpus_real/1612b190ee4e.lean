import Mathlib.Data.Finsupp.Lex

variable {α N : Type*}
namespace Finsupp
section NHasZero
variable [Zero N]
variable [LinearOrder α]

theorem Lex.lhs_single_strictAnti : StrictAnti fun (a : α) ↦ toLex (single a 1) := by
  intro a b h
  simp only [LT.lt, Finsupp.lex_def]
  simp only [ofLex_toLex, Nat.lt_eq]
  use a
  constructor
  · intro d hd
    simp only [Finsupp.single_eq_of_ne hd.ne, Finsupp.single_eq_of_ne (hd.trans h).ne]
  · simp [h.ne']

end NHasZero
end Finsupp
