import Mathlib.Data.Matrix.Mul

universe u u' v w
variable {l m n o : Type*}
variable {R : Type*} {S : Type*} {α : Type v} {β : Type w}
open Matrix
section DotProduct
variable [Fintype m] [Fintype n]
section MulOneClass
variable [MulOneClass α] [AddCommMonoid α]
end MulOneClass
section NonUnitalNonAssocSemiring
variable [NonUnitalNonAssocSemiring α] (u v w : m → α) (x y : n → α)
end NonUnitalNonAssocSemiring
section NonUnitalNonAssocSemiringDecidable
variable [DecidableEq m] [NonUnitalNonAssocSemiring α] (v w : m → α)
end NonUnitalNonAssocSemiringDecidable
section NonAssocSemiring
variable [NonAssocSemiring α]
end NonAssocSemiring
section NonUnitalNonAssocRing
variable [NonUnitalNonAssocRing α] (u v w : m → α)
end NonUnitalNonAssocRing
section DistribMulAction
variable [Mul α] [AddCommMonoid α] [DistribSMul R α]
end DistribMulAction
section CommRing
variable [CommRing α] [Nontrivial m] [Nontrivial α]
end CommRing
end DotProduct
open Matrix
namespace Matrix
section AddCommMonoid
variable [AddCommMonoid α] [Mul α]
end AddCommMonoid
section NonUnitalNonAssocSemiring
variable [NonUnitalNonAssocSemiring α]
end NonUnitalNonAssocSemiring
section NonAssocSemiring
variable [NonAssocSemiring α]
end NonAssocSemiring
section NonUnitalSemiring
variable [NonUnitalSemiring α] [Fintype m] [Fintype n]
end NonUnitalSemiring
section Semiring
variable [Semiring α]
end Semiring
section NonUnitalNonAssocRing
variable [NonUnitalNonAssocRing α] [Fintype n]
end NonUnitalNonAssocRing
section Semiring
variable [Semiring α]
end Semiring
section CommSemiring
variable [CommSemiring α]
end CommSemiring
end Matrix
section IsStablyFiniteRing
variable {R S F : Type*} [NonAssocSemiring R] [NonAssocSemiring S]
end IsStablyFiniteRing
open Matrix
namespace Matrix

theorem lhs_vecMulVec_eq_zero [MulZeroClass α] [NoZeroDivisors α] {a : m → α} {b : n → α} :
    vecMulVec a b = 0 ↔ a = 0 ∨ b = 0 := by
  simp only [← ext_iff, vecMulVec_apply, Matrix.zero_apply, mul_eq_zero, funext_iff, Pi.zero_apply,
    forall_or_left, forall_or_right]

end Matrix
