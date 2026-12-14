import Mathlib.AlgebraicGeometry.EllipticCurve.DivisionPolynomial.Basic

open Polynomial
open scoped Polynomial.Bivariate
universe r s u v
namespace WeierstrassCurve
variable {R : Type r} {S : Type s} [CommRing R] [CommRing S] (W : WeierstrassCurve R)
section Ψ₂Sq
end Ψ₂Sq
section preΨ'
end preΨ'
section preΨ
end preΨ
section ΨSq
end ΨSq
section Ψ
open WeierstrassCurve (Ψ)
end Ψ
section Φ
open WeierstrassCurve (Φ)

theorem lhs_Φ_three : W.Φ 3 = X * W.Ψ₃ ^ 2 - W.preΨ₄ * W.Ψ₂Sq := by
  rw [show 3 = ((2 : ℕ) + 1 : ℤ) by rfl, Φ_ofNat, preΨ'_three, ite_eq_left <| by decide, mul_one,
    preΨ'_four, preΨ'_two, mul_one, ite_eq_left even_two]

end Φ
end WeierstrassCurve
