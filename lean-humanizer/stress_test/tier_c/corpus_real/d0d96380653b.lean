import Mathlib.LinearAlgebra.AffineSpace.Independent

noncomputable section
open Finset Function Module
open scoped Affine
section AffineIndependent
variable (k : Type*) {V : Type*} {P : Type*} [Ring k] [AddCommGroup V] [Module k V]
variable [AffineSpace V P] {ι : Type*}
variable {k}

theorem lhs_affineIndepOn_iff_linearIndepOn_vsub {p : ι → P} {s : Set ι} {i : ι} (hi : i ∈ s) :
    AffineIndepOn k p s ↔ LinearIndepOn k (fun j ↦ p j -ᵥ p i) (s \ {i}) := by
  rw [← affineIndependent_subtypeVal_iff, affineIndependent_iff_linearIndependent_vsub _ _ ⟨i, hi⟩,
    ← linearIndependent_set_coe_iff]
  exact linearIndependent_equiv'
    ((Equiv.subtypeEquivRight (by simp)).trans (Equiv.Set.sep s (· ≠ i)).symm) rfl

end AffineIndependent
end
