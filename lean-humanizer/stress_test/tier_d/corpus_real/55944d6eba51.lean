import Mathlib.Algebra.Star.SelfAdjoint

open Function
variable {R A : Type*}
namespace IsSelfAdjoint
section AddMonoid
variable [AddMonoid R] [StarAddMonoid R]
end AddMonoid
section AddGroup
variable [AddGroup R] [StarAddMonoid R]
end AddGroup
section AddCommMonoid
variable [AddCommMonoid R] [StarAddMonoid R]
end AddCommMonoid
section Semigroup
variable [Semigroup R] [StarMul R]
end Semigroup
section MulOneClass
variable [MulOneClass R] [StarMul R]
variable (R)
end MulOneClass
section Monoid
variable [Monoid R] [StarMul R]
end Monoid
section Semiring
open Ring
variable [NonAssocSemiring R] [StarRing R]
end Semiring
section CommSemigroup
variable [CommSemigroup R] [StarMul R]
end CommSemigroup
section CommSemiring
variable {α : Type*} [CommSemiring α] [StarRing α] {a : α}
open scoped ComplexConjugate
end CommSemiring
section Ring
variable [Ring R] [StarRing R]
end Ring
section Group
variable [Group R] [StarMul R]
end Group
section GroupWithZero
variable [GroupWithZero R] [StarMul R]
end GroupWithZero
section DivisionRing
variable [DivisionRing R] [StarRing R]
end DivisionRing
section Semifield
variable [Semifield R] [StarRing R]
end Semifield
section SMul

theorem lhs_smul [Star R] [Star A] [SMul R A] [StarModule R A]
    {r : R} (hr : IsSelfAdjoint r) {x : A} (hx : IsSelfAdjoint x) :
    IsSelfAdjoint (r • x) := by
  simp only [isSelfAdjoint_iff, star_smul, hr.star_eq, hx.star_eq]

end SMul
end IsSelfAdjoint
