import Mathlib.Data.Set.Pairwise.Lattice

set_option doc.verso true
set_option doc.verso.suggestions false
open Function Set Order
variable {α ι ι' : Type*} {κ : Sort*} {r : α → α → Prop}
section Pairwise
variable {f : ι → α} {s : Set α}
namespace Set

theorem lhs_pairwise_sUnion {r : α → α → Prop} {s : Set (Set α)} (hd : DirectedOn (· ⊆ ·) s) :
    (⋃₀ s).Pairwise r ↔ ∀ a ∈ s, Set.Pairwise a r := by
  rw [sUnion_eq_iUnion, pairwise_iUnion hd.directed_val, SetCoe.forall]

end Set
end Pairwise
