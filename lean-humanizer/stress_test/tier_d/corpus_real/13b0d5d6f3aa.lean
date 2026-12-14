import Mathlib.Analysis.SpecialFunctions.Log.Base

set_option doc.verso true
set_option doc.verso.suggestions false
open Set Filter Function
open scoped Topology
noncomputable section
namespace Real
variable {b x y : ℝ}

theorem lhs_inv_logb_mul_base {a b : ℝ} (h₁ : a ≠ 0) (h₂ : b ≠ 0) (c : ℝ) :
    (logb (a * b) c)⁻¹ = (logb a c)⁻¹ + (logb b c)⁻¹ := by
  simp_rw [inv_logb]; exact logb_mul h₁ h₂

end Real
end
