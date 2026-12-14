import Mathlib.Algebra.Quaternion

open Module
namespace QuaternionAlgebra
open scoped Quaternion
variable {S T R : Type*} {c₁ c₂ c₃ : R} (r x y : R) (a b : ℍ[R,c₁,c₂,c₃])
section Zero
variable [Zero R]
section One
variable [One R]
end One
end Zero
section Add
variable [Add R]
end Add
section AddZeroClass
variable [AddZeroClass R]
end AddZeroClass
section Neg
variable [Neg R]
end Neg
section AddGroup
variable [AddGroup R]
end AddGroup
section Ring
variable [Ring R]
end Ring
section SMul
variable [SMul S R] [SMul T R] (s : S)
end SMul
section AddCommGroupWithOne
variable [AddCommGroupWithOne R]
end AddCommGroupWithOne
variable [CommRing R]
section
variable (c₁ c₂ c₃)
end
section CharZero
variable [NoZeroDivisors R] [CharZero R]
end CharZero
open MulOpposite
end QuaternionAlgebra
open Quaternion
namespace Quaternion
variable {S T R : Type*} [CommRing R] (r x y : R) (a b : ℍ[R])
section CharZero
variable [NoZeroDivisors R] [CharZero R]
end CharZero
open MulOpposite
end Quaternion
namespace Quaternion
variable {R : Type*}
section LinearOrderedCommRing
variable [CommRing R] [LinearOrder R] [IsStrictOrderedRing R] {a : ℍ[R]}

theorem lhs_sq_eq_neg_normSq : a ^ 2 = -normSq a ↔ a.re = 0 := by
  simp_rw [← star_eq_neg]
  obtain rfl | hq0 := eq_or_ne a 0
  · simp
  · rw [← star_mul_self, ← mul_neg, ← neg_sq, sq, mul_left_inj' (neg_ne_zero.mpr hq0), eq_comm]

end LinearOrderedCommRing
end Quaternion
