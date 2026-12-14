import Mathlib.Algebra.GroupWithZero.WithZero

open Function
namespace WithZero
variable {M α β γ : Type*}
section One
variable [One α]
end One
section Mul
variable [Mul α]

theorem lhs_unzero_mul {x y : WithZero α} (hxy : x * y ≠ 0) :
    unzero hxy = unzero (left_ne_zero_of_mul hxy) * unzero (right_ne_zero_of_mul hxy) := by
  simp only [← coe_inj, coe_mul, coe_unzero]

end Mul
end WithZero
