import Mathlib.Combinatorics.Matroid.Closure

open Set
namespace Matroid
variable {ι α : Type*} {M : Matroid α} {F X Y : Set α} {e f : α}
section IsFlat
end IsFlat

theorem lhs_closure_union_closure_left_eq (M : Matroid α) (X Y : Set α) :
    M.closure (M.closure X ∪ Y) = M.closure (X ∪ Y) := by
  rw [← closure_closure_union_closure_eq_closure_union, closure_closure,
    closure_closure_union_closure_eq_closure_union]

end Matroid
