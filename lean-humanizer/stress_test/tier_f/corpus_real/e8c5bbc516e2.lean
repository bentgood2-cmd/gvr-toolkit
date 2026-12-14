import Mathlib.Algebra.Ring.Divisibility.Basic

variable {α β : Type*}
section Semigroup
variable [Semigroup α] [Semigroup β] {F : Type*} [EquivLike F α β] [MulEquivClass F α β]
end Semigroup
section DistribSemigroup
variable [Add α] [Semigroup α]
end DistribSemigroup
section Semiring
variable [Semiring α] {a b c : α} {m n : ℕ}
end Semiring
section NonUnitalCommSemiring
variable [NonUnitalCommSemiring α]
end NonUnitalCommSemiring
section Semigroup
variable [Semigroup α] [HasDistribNeg α] {a b : α}
end Semigroup
section NonUnitalRing
variable [NonUnitalRing α] {a b c : α}
end NonUnitalRing
section Ring
variable [Ring α] {a b : α}
end Ring
section NonUnitalCommRing
variable [NonUnitalCommRing α]

theorem lhs_dvd_mul_sub_mul {k a b x y : α} (hab : k ∣ a - b) (hxy : k ∣ x - y) :
    k ∣ a * x - b * y := by
  convert dvd_add (hxy.mul_left a) (hab.mul_right y)
  rw [mul_sub_left_distrib, mul_sub_right_distrib]
  simp only [sub_eq_add_neg, add_assoc, neg_add_cancel_left]

end NonUnitalCommRing
