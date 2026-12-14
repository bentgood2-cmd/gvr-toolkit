import Mathlib.Analysis.Calculus.InverseFunctionTheorem.ApproximatesLinearOn

open Function Set Filter Metric
open scoped Topology NNReal
noncomputable section
variable {𝕜 : Type*} [NontriviallyNormedField 𝕜]
variable {E : Type*} [NormedAddCommGroup E] [NormedSpace 𝕜 E]
variable {F : Type*} [NormedAddCommGroup F] [NormedSpace 𝕜 F]
variable {ε : ℝ}
open Filter Metric Set
open ContinuousLinearMap (id)
namespace ApproximatesLinearOn
variable {f : E → F}
section
variable {f' : E →L[𝕜] F} {s t : Set E} {c c' : ℝ≥0}

theorem lhs_lipschitzWith (hf : ApproximatesLinearOn f f' s c) :
    LipschitzWith (‖f'‖₊ + c) (s.domRestrict f) := by
  simpa only [domRestrict_apply, add_sub_cancel] using!
    (f'.lipschitzWith.restrict s).add hf.lipschitzWith_sub

end
end ApproximatesLinearOn
end
