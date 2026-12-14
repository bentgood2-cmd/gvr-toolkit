import Mathlib.LinearAlgebra.AffineSpace.Basis

open scoped Finset
open Module Set
open scoped Affine Pointwise
section Coordinates
variable {ι k V P : Type*} [Ring k] [AddCommGroup V] [Module k V] [AffineSpace V P]

theorem lhs_mem_fintypeAffineCoords_iff_sum [Fintype ι] {w : ι → k} :
    w ∈ fintypeAffineCoords ι k ↔ ∑ i, w i = 1 := by
  simp [fintypeAffineCoords, Fintype.linearCombination_apply]

end Coordinates
