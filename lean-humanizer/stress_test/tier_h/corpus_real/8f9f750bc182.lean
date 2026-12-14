import Mathlib.Algebra.GroupWithZero.Defs

universe u
variable {G₀ : Type u} {M₀ : Type*}
section IsLeftCancelMulZero
section Mul
variable [Mul M₀] [Zero M₀] [IsLeftCancelMulZero M₀] {a b c : M₀}
end Mul
variable [MulZeroClass M₀] [IsLeftCancelMulZero M₀] {a b c : M₀}
end IsLeftCancelMulZero
section IsRightCancelMulZero
section Mul
variable [Mul M₀] [Zero M₀] [IsRightCancelMulZero M₀] {a b c : M₀}
end Mul
variable [MulZeroClass M₀] [IsRightCancelMulZero M₀] {a b c : M₀}
end IsRightCancelMulZero
section MonoidWithZero
variable [MonoidWithZero M₀]
end MonoidWithZero
section MulZeroClass
variable (M₀) [MulZeroClass M₀]
end MulZeroClass
section CommMagma
variable [CommMagma M₀] [Zero M₀]
end CommMagma
section MulDivCancelClass
variable [MonoidWithZero M₀] [Div M₀] [MulDivCancelClass M₀]
end MulDivCancelClass
section MulDivCancelClass
variable [CommMonoidWithZero M₀] [Div M₀] [MulDivCancelClass M₀]
end MulDivCancelClass
section GroupWithZero
variable [GroupWithZero G₀] {a : G₀}
end GroupWithZero
section GroupWithZero
variable [GroupWithZero G₀] {a b : G₀}
end GroupWithZero
section MulZeroClass
variable [MulZeroClass M₀]

theorem lhs_noZeroDivisors_iff_left_eq_zero_of_mul :
    NoZeroDivisors M₀ ↔ ∀ x : M₀, x ≠ 0 → ∀ y, y * x = 0 → y = 0 := by
  simp only [noZeroDivisors_iff, or_iff_not_imp_right]
  exact ⟨fun h b hb a eq ↦ h eq hb, fun h a b eq hb ↦ h b hb a eq⟩

end MulZeroClass
