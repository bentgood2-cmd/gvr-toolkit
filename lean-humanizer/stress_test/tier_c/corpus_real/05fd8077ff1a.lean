import Mathlib.Algebra.Polynomial.Splits

variable {R : Type*}
open AddMonoidAlgebra
namespace Polynomial
section Semiring
variable [Semiring R]
end Semiring
section CommSemiring
variable [CommSemiring R]
end CommSemiring
section Ring
variable [Ring R]

theorem Splits.lhs_neg {f : R[X]} (hf : Splits f) : Splits (-f) := by
  rw [← neg_one_mul, ← C_1, ← C_neg]
  exact hf.C_mul (-1)

end Ring
end Polynomial
