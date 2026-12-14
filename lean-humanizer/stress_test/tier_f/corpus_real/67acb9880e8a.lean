import Mathlib.Algebra.Ring.Subgroup

set_option doc.verso true
set_option doc.verso.suggestions false
open scoped Pointwise
variable {R M : Type*}
namespace AddSubgroup
section NonUnitalNonAssocRing
variable [NonUnitalNonAssocRing R]
end NonUnitalNonAssocRing
section Semiring
variable [Semiring R] [AddCommGroup M] [Module R M]

theorem lhs_zero_smul (s : AddSubgroup M) : (0 : R) • s = ⊥ := by
  simp [eq_bot_iff_forall, pointwise_smul_def]

end Semiring
end AddSubgroup
