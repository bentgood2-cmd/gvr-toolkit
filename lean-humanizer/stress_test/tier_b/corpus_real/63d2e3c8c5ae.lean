import Mathlib.Data.Set.Lattice.Bounded

open Function
variable {α β γ : Type*} {ι ι₂ : Sort*} {κ : ι → Sort*}
namespace Set

theorem lhs_sInter_eq_compl_sUnion_compl (S : Set (Set α)) : ⋂₀ S = (⋃₀ (compl '' S))ᶜ := by
  rw [← compl_compl (⋂₀ S), compl_sInter]

end Set
