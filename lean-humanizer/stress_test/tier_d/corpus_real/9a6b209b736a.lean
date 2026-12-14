import Mathlib.AlgebraicGeometry.EllipticCurve.NormalForms

variable {R : Type*} [CommRing R] {F : Type*} [Field F] (W : WeierstrassCurve R)
namespace WeierstrassCurve
section Quantity
variable [W.IsCharNeTwoNF]
end Quantity
section VariableChange
variable [Invertible (2 : R)]
end VariableChange
section Quantity
variable [W.IsShortNF]
variable [CharP R 3]
variable (W : WeierstrassCurve F) [W.IsElliptic] [W.IsShortNF]
end Quantity
section VariableChange
variable [Invertible (2 : R)] [Invertible (3 : R)]
end VariableChange
section Quantity
variable [W.IsCharThreeJNeZeroNF]
variable [CharP R 3]
variable (W : WeierstrassCurve F) [W.IsElliptic] [W.IsCharThreeJNeZeroNF] [CharP F 3]
end Quantity
section VariableChange
variable [CharP R 3] [CharP F 3]
variable (W : WeierstrassCurve F)
end VariableChange
section Quantity
variable [W.IsCharTwoJNeZeroNF]
variable [CharP R 2]

theorem lhs_Δ_of_isCharTwoJNeZeroNF_of_char_two : W.Δ = W.a₆ := by
  rw [Δ, b₂_of_isCharTwoJNeZeroNF_of_char_two, b₄_of_isCharTwoJNeZeroNF,
    b₆_of_isCharTwoJNeZeroNF_of_char_two, b₈_of_isCharTwoJNeZeroNF_of_char_two]
  linear_combination -W.a₆ * CharP.cast_eq_zero R 2

end Quantity
end WeierstrassCurve
