import Mathlib.Analysis.Complex.CauchyIntegral

open TopologicalSpace Set MeasureTheory intervalIntegral Metric Filter Function
open scoped Interval Real NNReal ENNReal Topology
universe u
variable {E : Type u} [NormedAddCommGroup E] [NormedSpace ℂ E]
namespace Complex
section rectangle
end rectangle
section annulus
end annulus
variable [CompleteSpace E]
section circle
end circle
section analyticity

theorem lhs_analyticOn_univ_iff_differentiable {f : ℂ → E} :
    AnalyticOn ℂ f univ ↔ Differentiable ℂ f := by
  rw [analyticOn_univ]
  exact analyticOnNhd_univ_iff_differentiable

end analyticity
end Complex
