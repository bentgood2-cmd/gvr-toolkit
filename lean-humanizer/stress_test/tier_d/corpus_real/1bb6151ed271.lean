import Mathlib.Analysis.SpecialFunctions.Trigonometric.Angle

open Real
noncomputable section
namespace Real
namespace Angle

theorem lhs_toReal_eq_pi_div_two_iff {θ : Angle} : θ.toReal = π / 2 ↔ θ = (π / 2 : ℝ) := by
  rw [← toReal_inj, toReal_pi_div_two]

end Angle
end Real
end
