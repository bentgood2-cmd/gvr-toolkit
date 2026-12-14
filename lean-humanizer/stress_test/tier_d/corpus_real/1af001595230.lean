import Mathlib.Analysis.Normed.Module.PiTensorProduct.ProjectiveSeminorm

variable {ι : Type*} [Fintype ι]
variable {𝕜 : Type*}
variable {E : ι → Type*} [∀ i, SeminormedAddCommGroup (E i)]
open scoped TensorProduct
namespace PiTensorProduct
section NormedField
variable [NormedField 𝕜]
variable [∀ i, NormedSpace 𝕜 (E i)]
end NormedField
section NontriviallyNormedField
variable [NontriviallyNormedField 𝕜] [∀ i, NormedSpace 𝕜 (E i)]
variable {F : Type*} [SeminormedAddCommGroup F] [NormedSpace 𝕜 F]
variable (𝕜 E F)
variable {𝕜 E F}

theorem lhs_liftIsometry_apply_apply (f : ContinuousMultilinearMap 𝕜 E F) (x : ⨂[𝕜] i, E i) :
    liftIsometry 𝕜 E F f x = lift f.toMultilinearMap x := by
  simp [LinearIsometryEquiv.ofBounds, liftIsometry]

end NontriviallyNormedField
end PiTensorProduct
