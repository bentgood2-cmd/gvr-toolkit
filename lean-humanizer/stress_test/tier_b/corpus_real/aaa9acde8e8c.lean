import Mathlib.FieldTheory.Finite.Extension

noncomputable section
variable (k : Type*) [Field k] [Finite k]
variable (p : ℕ) [Fact p.Prime] [CharP k p]
variable (n : ℕ) [NeZero n]
open Polynomial
namespace FiniteField

theorem Extension.lhs_frob_apply {x : Extension k p n} :
    frob k p n x = x ^ Nat.card k := by
  simp [frob, ← Nat.card_eq_fintype_card]

end FiniteField
end
