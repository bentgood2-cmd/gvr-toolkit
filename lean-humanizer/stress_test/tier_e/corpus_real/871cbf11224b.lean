import Mathlib.MeasureTheory.VectorMeasure.WithDensityVec

open Set Filter
open scoped Topology ENNReal
namespace MeasureTheory.VectorMeasure
local infixr:25 " →ₛ " => SimpleFunc
variable {X E F G : Type*} {mX : MeasurableSpace X}
  [NormedAddCommGroup E] [NormedSpace ℝ E]
  [NormedAddCommGroup F] [NormedSpace ℝ F]
  [NormedAddCommGroup G] [NormedSpace ℝ G]
  {μ : VectorMeasure X F} {f g : X → E} {B : E →L[ℝ] F →L[ℝ] G} {s : Set X}

theorem lhs_withDensity_zero : μ.withDensity 0 B = 0 := by
  ext s hs
  simp [withDensity_apply]

end MeasureTheory.VectorMeasure
