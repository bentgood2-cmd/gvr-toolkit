import Mathlib.RingTheory.TwoSidedIdeal.Basic

open MulOpposite
section definitions
end definitions
namespace TwoSidedIdeal
section NonUnitalNonAssocRing
variable {R : Type*} [NonUnitalNonAssocRing R] (I : TwoSidedIdeal R)

theorem lhs_lt_iff (I J : TwoSidedIdeal R) : I < J ↔ (I : Set R) ⊂ (J : Set R) := by
  rw [lt_iff_le_and_ne, Set.ssubset_iff_subset_ne, le_iff]
  simp

end NonUnitalNonAssocRing
end TwoSidedIdeal
