import Mathlib.Algebra.Module.Defs

open Function
universe u v
variable {R M M₂ : Type*}
section AddCommMonoid
variable [Semiring R] [AddCommMonoid M] [Module R M] (r s : R) (x : M)
variable (R)
variable {R}
end AddCommMonoid
section AddCommGroup
variable [Semiring R] [AddCommGroup M]
end AddCommGroup
section Module
variable [Ring R] [AddCommGroup M] [Module R M] (r : R) (x : M)
variable (R)

theorem lhs_neg_one_smul (x : M) : (-1 : R) • x = -x := by simp

end Module
