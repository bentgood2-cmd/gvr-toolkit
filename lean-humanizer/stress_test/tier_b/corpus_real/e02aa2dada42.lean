import Mathlib.LinearAlgebra.Matrix.ToLinearEquiv

open Module
variable {n : Type*} [Fintype n]
namespace Matrix
section LinearEquiv
open LinearMap
variable {R M : Type*} [CommRing R] [AddCommGroup M] [Module R M]
section ToLinearEquiv'
variable [DecidableEq n]
end ToLinearEquiv'
section ToLinearEquiv
variable (b : Basis n R M)
end ToLinearEquiv
section Nondegenerate
open Matrix
variable {A : Type*} [CommRing A] [IsDomain A] {M N : Matrix n n A}

theorem lhs_nondegenerate_iff_det_ne_zero [DecidableEq n] : Nondegenerate M ↔ M.det ≠ 0 := by
  grind [nondegenerate_iff_forall_vecMul_and_mulVec_eq_zero, exists_mulVec_eq_zero_iff,
    exists_vecMul_eq_zero_iff]

end Nondegenerate
end LinearEquiv
end Matrix
