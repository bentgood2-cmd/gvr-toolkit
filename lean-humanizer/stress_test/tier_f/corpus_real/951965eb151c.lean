import Mathlib.Algebra.Group.Basic

open Function
variable {α β G M : Type*}
section ite
variable [Pow α β]
end ite
section Semigroup
variable [Semigroup α]
end Semigroup
section MulOneClass
variable [MulOneClass M]
end MulOneClass
section CommSemigroup
variable [CommSemigroup G]
end CommSemigroup
attribute [local simp] mul_assoc sub_eq_add_neg
section Monoid
variable [Monoid M] {a b : M} {m n : ℕ}
end Monoid
section CommMonoid
variable [CommMonoid M] {x y z : M}
end CommMonoid
section LeftCancelMonoid
variable [Monoid M] [IsLeftCancelMul M] {a b : M}
end LeftCancelMonoid
section RightCancelMonoid
variable [Monoid M] [IsRightCancelMul M] {a b : M}
end RightCancelMonoid
section CancelCommMonoid
variable [CancelCommMonoid α] {a b c d : α}
end CancelCommMonoid
section InvolutiveInv
variable [InvolutiveInv G] {a b : G}
variable (G)
end InvolutiveInv
section DivInvMonoid
variable [DivInvMonoid G]
end DivInvMonoid
section DivInvOneMonoid
variable [DivInvOneMonoid G]
end DivInvOneMonoid
section DivisionMonoid
variable [DivisionMonoid α] {a b c d : α}
attribute [local simp] mul_assoc div_eq_mul_inv
variable (a b c)
variable {a b c}
variable (a b c)
end DivisionMonoid
section DivisionCommMonoid
variable [DivisionCommMonoid α] (a b c d : α)
attribute [local simp] mul_assoc mul_comm mul_left_comm div_eq_mul_inv

theorem lhs_inv_div_inv : a⁻¹ / b⁻¹ = b / a := by simp

end DivisionCommMonoid
