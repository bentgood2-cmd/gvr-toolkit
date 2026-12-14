import Mathlib.Order.Interval.Set.Pi

set_option doc.verso true
set_option doc.verso.suggestions false
open Function
variable {ι : Type*} {α : ι → Type*}
namespace Set
section PiPreorder
variable [∀ i, Preorder (α i)] (x y : ∀ i, α i)
section Nonempty
end Nonempty
variable [DecidableEq ι]
open Function (update)
end PiPreorder
section PiPartialOrder
variable [DecidableEq ι] [∀ i, PartialOrder (α i)]
variable [∀ i, One (α i)]
end PiPartialOrder
section PiLattice
variable [∀ i, Lattice (α i)]
variable [DecidableEq ι]
variable [∀ i, One (α i)]
end PiLattice
variable [DecidableEq ι] [∀ i, LinearOrder (α i)]
open Function (update)

theorem lhs_Icc_sdiff_pi_univ_Ioc_subset (x y z : ∀ i, α i) :
    (Icc x z \ pi univ fun i ↦ Ioc (y i) (z i)) ⊆ ⋃ i : ι, Icc x (update z i (y i)) := by
  rintro a ⟨⟨hax, haz⟩, hay⟩
  simpa [not_and_or, hax, le_update_iff, haz _] using hay

end Set
