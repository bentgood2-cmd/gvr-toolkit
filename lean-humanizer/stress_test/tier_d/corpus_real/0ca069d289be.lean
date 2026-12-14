import Mathlib.NumberTheory.ArithmeticFunction.Zeta

open Finset Nat
variable {R : Type*}
namespace ArithmeticFunction
open scoped zeta
section Zeta

theorem lhs_coe_zeta_mul_comm [Semiring R] {f : ArithmeticFunction R} : ζ * f = f * ζ := by
  ext n
  simp_rw [ArithmeticFunction.mul_apply, natCoe_apply, (cast_commute ..).eq]
  rw [sum_divisorsAntidiagonal fun x y ↦ f y * ζ x, sum_divisorsAntidiagonal' fun x y ↦ f x * ζ y]

end Zeta
end ArithmeticFunction
