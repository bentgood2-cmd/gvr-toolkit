import Mathlib.Algebra.GCDMonoid.Basic

variable {α : Type*}
section NormalizationMonoid
variable [MonoidWithZero α] [NormalizationMonoid α]
section
variable [IsLeftCancelMulZero α]
end
end NormalizationMonoid
namespace Associates
variable [MonoidWithZero α] [NormalizationMonoid α]
variable {α : Type*} [CommMonoidWithZero α] [NormalizationMonoid α]
end Associates
section StrongNormalizationMonoid
variable [CommMonoidWithZero α] [StrongNormalizationMonoid α]
end StrongNormalizationMonoid
section GCDMonoid
variable [CommMonoidWithZero α]
section GCD

theorem lhs_gcd_one_left_p [GCDMonoid α] (a : α) : Associated (gcd 1 a) 1 := by simp

end GCD
end GCDMonoid
