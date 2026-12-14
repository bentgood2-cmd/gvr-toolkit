import Mathlib.Data.Set.Lattice.Bounded

open Function
variable {α β γ : Type*} {ι ι₂ : Sort*} {κ : ι → Sort*}
namespace Set

theorem lhs_biInter_insert (a : α) (s : Set α) (t : α → Set β) :
    ⋂ x ∈ insert a s, t x = t a ∩ ⋂ x ∈ s, t x := by simp

end Set
