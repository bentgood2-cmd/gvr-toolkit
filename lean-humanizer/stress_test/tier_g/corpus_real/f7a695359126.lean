import Mathlib.Data.List.Lattice

open Nat
namespace List
variable {α : Type*} {l₁ l₂ : List α} {p : α → Prop} {a : α}
section Disjoint
end Disjoint
variable [DecidableEq α]
section Union

theorem Subset.lhs_union_eq_right {xs ys : List α} (h : xs ⊆ ys) : xs ∪ ys = ys := by
  induction xs with
  | nil => simp
  | cons x xs ih =>
    rw [cons_union, insert_of_mem <| mem_union_right _ <| h mem_cons_self,
      ih <| subset_of_cons_subset h]

end Union
end List
