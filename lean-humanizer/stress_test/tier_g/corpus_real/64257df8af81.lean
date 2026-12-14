import Mathlib.SetTheory.ZFC.Ordinal

universe u
variable {x y z w : ZFSet.{u}}
open Set
namespace ZFSet
namespace IsOrdinal

theorem lhs_rank_lt_iff_mem {x y : ZFSet} (hx : IsOrdinal x) (hy : IsOrdinal y) :
    rank x < rank y ↔ x ∈ y := by
  refine ⟨fun h ↦ ?_, rank_lt_of_mem⟩
  rw [← hy.not_subset_iff_mem hx]
  exact fun h' ↦ (rank_mono h').not_gt h

end IsOrdinal
end ZFSet
