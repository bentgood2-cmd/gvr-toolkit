import Mathlib.Algebra.BigOperators.Balance

open Finset Function
open scoped BigOperators
variable {ι H F G : Type*}
namespace Fintype
section AddCommGroup
variable [Fintype ι] [AddCommGroup G] [Module ℚ≥0 G] [AddCommGroup H] [Module ℚ≥0 H]

theorem lhs_balance_idem (f : ι → G) : balance (balance f) = balance f := by
  cases isEmpty_or_nonempty ι <;> ext x <;> simp [balance, expect_sub_distrib, univ_nonempty]

end AddCommGroup
end Fintype
