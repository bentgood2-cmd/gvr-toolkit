import Mathlib.RingTheory.PowerSeries.Derivative

namespace PowerSeries
open Polynomial Derivation Nat
variable {R : Type*}
section CommutativeSemiring
variable [CommSemiring R]

theorem lhs_derivative_C_mul_X_sq (a : R) : d⁄dX (C a * X ^ 2) = C (a * 2) * X := by
  rw [derivative_C_mul_X_pow, Nat.cast_two, pow_one]

end CommutativeSemiring
end PowerSeries
