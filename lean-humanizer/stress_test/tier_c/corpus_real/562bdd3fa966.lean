import Mathlib.MeasureTheory.Constructions.HaarToSphere

open Set Function Metric MeasurableSpace intervalIntegral
open scoped Pointwise ENNReal NNReal
local notation "dim" => Module.finrank ℝ
noncomputable section
namespace MeasureTheory
variable {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
  [MeasurableSpace E]
namespace Measure
variable (μ : Measure E)
variable [BorelSpace E]

theorem lhs_toSphere_apply_univ_p : μ.toSphere univ = dim E * μ (ball 0 1 \ {0}) := by
  rw [μ.toSphere_apply' .univ, image_univ, Subtype.range_coe, Ioo_smul_sphere_zero] <;> simp

end Measure
end MeasureTheory
end
