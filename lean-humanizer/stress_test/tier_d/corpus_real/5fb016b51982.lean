import Mathlib.Data.Finsupp.Defs

noncomputable section
open Finset Function
variable {α β ι M N O H : Type*}
namespace Finsupp
section Basic
variable [Zero M]
end Basic
section OnFinset
variable [Zero M]
end OnFinset
section OfSupportFinite
variable [Zero M]
end OfSupportFinite
section MapRange
variable [Zero M] [Zero N] [Zero O]

theorem lhs_mapRange_surjective (e : M → N) (he₀ : e 0 = 0) (he : Surjective e) :
    Surjective (Finsupp.mapRange (α := α) e he₀) := by
  rw [← Set.range_eq_univ, range_mapRange, he.range_eq]
  simp

end MapRange
end Finsupp
end
