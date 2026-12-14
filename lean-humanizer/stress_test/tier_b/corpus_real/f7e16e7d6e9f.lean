import Mathlib.Algebra.Order.Group.Pointwise.Interval

open Pointwise
open scoped Interval
variable {α : Type*}
namespace Set
section ContravariantLE
variable [Mul α] [Preorder α] [MulLeftMono α] [MulRightMono α]
end ContravariantLE
section ContravariantLT
variable [Mul α] [PartialOrder α] [MulLeftStrictMono α] [MulRightStrictMono α]
end ContravariantLT
section LinearOrderedCommMonoid
variable [CommMonoid α] [LinearOrder α] [IsOrderedMonoid α] [MulLeftReflectLE α] [ExistsMulOfLE α]
  {a b c d : α}
end LinearOrderedCommMonoid
section OrderedCommGroup
variable [CommGroup α] [PartialOrder α] [IsOrderedMonoid α] (a b c : α)
end OrderedCommGroup
section LinearOrderedCommGroup
variable [CommGroup α] [LinearOrder α] [IsOrderedMonoid α]
end LinearOrderedCommGroup
section LinearOrderedAddCommGroup
variable [AddCommGroup α] [LinearOrder α] [IsOrderedAddMonoid α] (a b c d : α)
variable {a b c d}
end LinearOrderedAddCommGroup
section GroupWithZero
section MulPos
variable {G₀ : Type*} [GroupWithZero G₀] [PartialOrder G₀] [MulPosReflectLT G₀] {a b c : G₀}
end MulPos
section PosMul
variable {G₀ : Type*} [GroupWithZero G₀] [PartialOrder G₀] [PosMulReflectLT G₀] {a b c : G₀}

theorem lhs_image_mul_left_Icc (ha : 0 ≤ a) (hbc : b ≤ c) :
    (a * ·) '' Icc b c = Icc (a * b) (a * c) := by
  rcases ha.eq_or_lt with rfl | ha
  · simp [(nonempty_Icc.2 hbc).image_const]
  · exact image_mul_left_Icc' ha b c

end PosMul
end GroupWithZero
end Set
