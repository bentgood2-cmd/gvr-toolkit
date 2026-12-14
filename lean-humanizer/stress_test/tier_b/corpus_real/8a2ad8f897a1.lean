import Mathlib.Data.Set.Lattice.Indexed

open Function
variable {α β γ : Type*} {ι ι' ι₂ : Sort*} {κ : ι → Sort*} {κ' : ι' → Sort*}
namespace Set

theorem lhs_iUnion_ofPred (P : ι → α → Prop) : ⋃ i, { x : α | P i x } = { x : α | ∃ i, P i x } := by
  ext
  exact mem_iUnion

end Set
