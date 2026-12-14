import Mathlib.Combinatorics.Matroid.Minor.Contract

open Set
variable {α : Type*} {M : Matroid α} {e : α} {I J R D B X Y K : Set α}
namespace Matroid
section Contract
variable {C C₁ C₂ : Set α}

theorem IsBasis.lhs_contract_isBasis_union_union (h : M.IsBasis (J ∪ I) (X ∪ I))
    (hJI : Disjoint J I) (hXI : Disjoint X I) : (M ／ I).IsBasis J X := by
  refine (isBasis'_iff_isBasis ?_).1 <| h.isBasis'.contract_isBasis_union_union hJI hXI
  rw [contract_ground, subset_sdiff, and_iff_left hXI]
  exact subset_union_left.trans h.subset_ground

end Contract
end Matroid
