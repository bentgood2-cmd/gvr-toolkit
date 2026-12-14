import Mathlib.Algebra.Group.Pointwise.Set.Basic

open Function MulOpposite
variable {F α β : Type*}
namespace Set
section One
variable [One α] {s : Set α} {a : α}
open scoped Pointwise
end One
section Inv
open scoped Pointwise
section Inv
variable [Inv α] {s t : Set α} {a : α}
end Inv
section InvolutiveInv
variable [InvolutiveInv α] {s t : Set α} {a : α}
open MulOpposite
end InvolutiveInv
end Inv
open scoped Pointwise
section Mul
variable [Mul α] {s s₁ s₂ t t₁ t₂ u : Set α} {a b : α}
open MulOpposite
end Mul
section Div
variable [Div α] {s s₁ s₂ t t₁ t₂ u : Set α} {a b : α}
end Div
section CommSemigroup
variable [CommSemigroup α] {s t : Set α}
end CommSemigroup
section MulOneClass
variable [MulOneClass α]
end MulOneClass
section Monoid
variable [Monoid α] {s t : Set α} {a : α} {m n : ℕ}
end Monoid
section IsLeftCancelMul
variable [Mul α] [IsLeftCancelMul α] {s t : Set α}
end IsLeftCancelMul
section IsRightCancelMul
variable [Mul α] [IsRightCancelMul α] {s t : Set α}
end IsRightCancelMul
section CancelMonoid
variable [CancelMonoid α] {s : Set α} {a : α} {n : ℕ}
end CancelMonoid
open scoped Pointwise
section DivisionMonoid
variable [DivisionMonoid α] {s t : Set α} {n : ℤ}
end DivisionMonoid
section Group
variable [Group α] {s t : Set α} {a b : α}

theorem lhs_preimage_mul_right_one : (· * b) ⁻¹' 1 = {b⁻¹} := by
  rw [← image_mul_right', image_one, one_mul]

end Group
end Set
