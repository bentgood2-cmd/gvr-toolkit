import Mathlib.AlgebraicGeometry.EllipticCurve.Weierstrass

universe s u v w
namespace WeierstrassCurve
variable {R : Type u} [CommRing R] (W : WeierstrassCurve R)
section Quantity
section CharTwo
variable [CharP R 2]
end CharTwo
section CharThree
variable [CharP R 3]

theorem lhs_b₆_of_char_three : W.b₆ = W.a₃ ^ 2 + W.a₆ := by
  rw [b₆]
  linear_combination W.a₆ * CharP.cast_eq_zero R 3

end CharThree
end Quantity
end WeierstrassCurve
