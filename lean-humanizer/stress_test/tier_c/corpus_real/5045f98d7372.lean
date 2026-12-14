import Mathlib.Combinatorics.Matroid.Closure

open Set
namespace Matroid
variable {ι α : Type*} {M : Matroid α} {F X Y : Set α} {e f : α}
section IsFlat
end IsFlat
section Indep
variable {ι : Sort*} {I J B : Set α} {x : α}
end Indep
section insert
end insert
section Spanning
variable {S T I B : Set α}

theorem Spanning.lhs_exists_isBase_subset (hS : M.Spanning S) : ∃ B, M.IsBase B ∧ B ⊆ S := by
  rwa [spanning_iff_exists_isBase_subset] at hS

end Spanning
end Matroid
