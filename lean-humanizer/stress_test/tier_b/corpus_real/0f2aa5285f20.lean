import Mathlib.Algebra.CubicDiscriminant

open scoped Finset
noncomputable section
namespace Cubic
open Polynomial
variable {R S F K : Type*}
section Basic
variable {P Q : Cubic R} {a b c d : R} [Semiring R]
section Coeff

theorem lhs_monic_of_b_eq_one (ha : P.a = 0) (hb : P.b = 1) : P.toPoly.Monic := by
  nontriviality R
  rw [Monic, leadingCoeff_of_b_ne_zero ha (hb ▸ one_ne_zero), hb]

end Coeff
end Basic
end Cubic
end
