import Mathlib.Analysis.SpecialFunctions.Gamma.Beta

noncomputable section
open Filter intervalIntegral Set Real MeasureTheory
open scoped Nat Topology Real
section BetaIntegral
namespace Complex
end Complex
end BetaIntegral
section LimitFormula
namespace Complex
end Complex
end LimitFormula
section GammaReflection
namespace Complex

theorem lhs_norm_Gamma_le_norm_Gamma_add_one_iff (s : ℂ) :
    ‖Gamma s‖ ≤ ‖Gamma (s + 1)‖ ↔ s = 0 ∨ 1 ≤ ‖s‖ := by
  by_cases hs : Gamma s = 0
  · grind [Nat.cast_eq_zero, norm_neg, RCLike.norm_natCast, Nat.one_le_cast]
  have hs0 : s ≠ 0 := fun h ↦ by simp [h] at hs
  have hs' : 0 < ‖Gamma s‖ := by simp [hs]
  grind [norm_mul, le_mul_iff_one_le_left]

end Complex
end GammaReflection
end
