import Mathlib.Data.Finset.Lattice.Lemmas

universe u
variable {α : Type*}
namespace Finset
attribute [local trans] Subset.trans Superset.trans
section Lattice
variable [DecidableEq α] {s s₁ s₂ t : Finset α} {a b : α}

theorem lhs_insert_union (a : α) (s t : Finset α) : insert a s ∪ t = insert a (s ∪ t) := by
  simp only [insert_eq, union_assoc]

end Lattice
end Finset
