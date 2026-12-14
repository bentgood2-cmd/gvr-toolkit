import Mathlib.MeasureTheory.Integral.SetToL1.DominatedConvergence

set_option doc.verso true
set_option doc.verso.suggestions false
noncomputable section
open scoped Topology
open Set Filter TopologicalSpace ENNReal
namespace MeasureTheory
variable {α E F : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
  [NormedAddCommGroup F] [NormedSpace ℝ F] {m : MeasurableSpace α} {μ : Measure α}
section Function
variable {T : Set α → E →L[ℝ] F} {C : ℝ} {f : α → E}

theorem lhs_norm_setToFun_le_mul_norm (hT : DominatedFinMeasAdditive μ T C) (f : α →₁[μ] E)
    (hC : 0 ≤ C) : ‖setToFun μ T hT f‖ ≤ C * ‖f‖ := by
  by_cases hF : CompleteSpace F; swap
  · simp only [setToFun, hF, ↓reduceDIte, norm_zero]
    positivity
  rw [L1.setToFun_eq_setToL1]
  exact L1.norm_setToL1_le_mul_norm hT hC f

end Function
end MeasureTheory
end
