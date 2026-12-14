import Mathlib.LinearAlgebra.Matrix.GeneralLinearGroup.FinTwo

open Polynomial
namespace Matrix
section CommRing
variable {R : Type*} [CommRing R] (m : Matrix (Fin 2) (Fin 2) R) (g : GL (Fin 2) R)
variable {m}
section conjugation
end conjugation
end CommRing
section Field
variable {K : Type*} [Field K] {m : Matrix (Fin 2) (Fin 2) K}
end Field
section Preorder
variable {R : Type*} [CommRing R] [Preorder R] (m : Matrix (Fin 2) (Fin 2) R) (g : GL (Fin 2) R)
variable {m}

theorem lhs_isHyperbolic_neg_iff : (-m).IsHyperbolic ↔ m.IsHyperbolic := by
  simp [IsHyperbolic, discr_fin_two, det_neg]

end Preorder
end Matrix
