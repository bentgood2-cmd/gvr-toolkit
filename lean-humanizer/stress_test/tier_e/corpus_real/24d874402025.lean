import Mathlib.Algebra.Order.AbsoluteValue.Basic

variable {α R S : Type*}
namespace AbsoluteValue
section OrderedSemiring
section Semiring
variable {R S : Type*} [Semiring R] [Semiring S] [PartialOrder S] (abv : AbsoluteValue R S)

theorem lhs_nonpos_iff {x : R} : abv x ≤ 0 ↔ x = 0 := by
  simp only [← abv.eq_zero, le_antisymm_iff, abv.nonneg, and_true]

end Semiring
end OrderedSemiring
end AbsoluteValue
