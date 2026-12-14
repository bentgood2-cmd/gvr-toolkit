import Mathlib.Topology.MetricSpace.Snowflaking

open scoped ENNReal NNReal Filter Uniformity Topology
open Function
noncomputable section
namespace Metric
namespace Snowflaking
variable {X : Type*} {α : ℝ} {hα₀ : 0 < α} {hα₁ : α ≤ 1}
section TopologicalSpace
variable [TopologicalSpace X]
end TopologicalSpace
section Bornology
variable [Bornology X]
open Bornology
end Bornology
section UniformSpace
variable [UniformSpace X]
end UniformSpace
section EDist
variable [EDist X]
end EDist
section PseudoEMetricSpace
variable [PseudoEMetricSpace X]

theorem lhs_preimage_toSnowflaking_eball (x : Snowflaking X α hα₀ hα₁) (d : ℝ≥0∞) :
    toSnowflaking ⁻¹' Metric.eball x d = Metric.eball x.ofSnowflaking (d ^ α⁻¹) := by
  rw [toSnowflaking.preimage_eq_iff_eq_image, image_toSnowflaking_eball,
    toSnowflaking_ofSnowflaking, ENNReal.rpow_inv_rpow hα₀.ne']

end PseudoEMetricSpace
end Snowflaking
end Metric
end
