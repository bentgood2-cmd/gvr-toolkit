import Mathlib.MeasureTheory.Integral.CurveIntegral.Basic

open Metric MeasureTheory Set AffineMap Convex Filter
open scoped Topology Interval Pointwise unitInterval
section Defs
variable {𝕜 E F : Type*} [RCLike 𝕜] [NormedAddCommGroup E] [NormedSpace 𝕜 E]
  [NormedAddCommGroup F] [NormedSpace 𝕜 F] {a b : E}
end Defs
section PathOperations
variable {𝕜 E F : Type*} [RCLike 𝕜] [NormedAddCommGroup E] [NormedSpace 𝕜 E]
  [NormedAddCommGroup F] [NormedSpace 𝕜 F] {a b c d : E} {ω : E → E →L[𝕜] F}
  {γ γab : Path a b} {γbc : Path b c} {t : ℝ}

theorem lhs_curveIntegrable_segment [NormedSpace ℝ E] :
    CurveIntegrable ω (.segment a b) ↔
      IntervalIntegrable (fun t ↦ ω (lineMap a b t) (b - a)) volume 0 1 := by
  rw [CurveIntegrable, intervalIntegrable_congr]
  rw [uIoc_of_le zero_le_one]
  exact .mono Ioc_subset_Icc_self fun _t ↦ curveIntegralFun_segment ω a b

end PathOperations
