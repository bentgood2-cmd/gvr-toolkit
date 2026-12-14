import Mathlib.Algebra.Ring.Defs

universe u v
variable {α : Type u} {R : Type v}
section DistribMulOneClass
variable [Add α] [MulOneClass α]
end DistribMulOneClass
section NonAssocSemiring
variable [NonAssocSemiring α]
end NonAssocSemiring
section MulZeroClass
variable [MulZeroClass α] (P Q : Prop) [Decidable P] [Decidable Q] (a b : α)
end MulZeroClass
section CommSemiring
variable [CommSemiring α]

theorem lhs_add_mul_self_eq (a b : α) : (a + b) * (a + b) = a * a + 2 * a * b + b * b := by
  simp only [two_mul, add_mul, mul_add, add_assoc, mul_comm b]

end CommSemiring
