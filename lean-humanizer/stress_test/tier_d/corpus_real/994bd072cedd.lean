import Mathlib.LinearAlgebra.AffineSpace.Simplex.Basic

noncomputable section
open Finset Function Module
open scoped Affine
namespace Affine
variable (k : Type*) {V V₂ V₃ : Type*} (P P₂ P₃ : Type*)
variable [Ring k] [AddCommGroup V] [AddCommGroup V₂] [AddCommGroup V₃]
variable [Module k V] [Module k V₂] [Module k V₃]
variable [AffineSpace V P] [AffineSpace V₂ P₂] [AffineSpace V₃ P₃]
namespace Simplex
variable {P P₂ P₃}
variable {k}
section restrict
end restrict
end Simplex
end Affine
namespace Affine
namespace Simplex
variable {k V V₂ P P₂ : Type*} [Ring k] [AddCommGroup V] [Module k V] [AffineSpace V P]
variable [AddCommGroup V₂] [Module k V₂] [AffineSpace V₂ P₂]
section PartialOrder
variable [PartialOrder k]

theorem lhs_interior_eq_empty (s : Simplex k P 0) : s.interior = ∅ := by
  ext p
  simp only [Simplex.interior, Simplex.setInterior, Nat.reduceAdd, univ_unique, Fin.default_eq_zero,
    Fin.isValue, sum_singleton, Set.mem_Ioo, Set.mem_ofPred_eq, Set.mem_empty_iff_false, iff_false,
    not_exists, not_and]
  intro w h hi
  simpa [h] using hi 0

end PartialOrder
end Simplex
end Affine
end
