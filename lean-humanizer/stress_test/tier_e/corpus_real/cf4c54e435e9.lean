import Mathlib.Analysis.LConvolution

namespace MeasureTheory
open Measure
open scoped ENNReal
variable {G : Type*} {mG : MeasurableSpace G}
section NoGroup
variable [Mul G] [Inv G]

theorem lhs_mlconvolution_zero (f : G → ℝ≥0∞) (μ : Measure G) : f ⋆ₘₗ[μ] 0 = 0 := by
  ext; simp [mlconvolution]

end NoGroup
end MeasureTheory
