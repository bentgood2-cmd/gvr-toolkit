import Mathlib.Data.EReal.Basic

open Function ENNReal NNReal Set
noncomputable section
namespace EReal

theorem lhs_toReal_toENNReal {x : EReal} (hx : 0 ≤ x) : x.toENNReal.toReal = x.toReal := by
  by_cases h : x = ⊤
  · simp [h]
  · simp [h, toReal_nonneg hx]

end EReal
end
