import Mathlib.Analysis.InnerProductSpace.TensorProduct

variable {𝕜 E F G H : Type*} [RCLike 𝕜]
  [NormedAddCommGroup E] [InnerProductSpace 𝕜 E]
  [NormedAddCommGroup F] [InnerProductSpace 𝕜 F]
  [NormedAddCommGroup G] [InnerProductSpace 𝕜 G]
  [NormedAddCommGroup H] [InnerProductSpace 𝕜 H]
open scoped TensorProduct
namespace TensorProduct
open scoped ComplexOrder
open Module
section isometry
end isometry
end TensorProduct
namespace ContinuousLinearMap
open TensorProduct
variable (G)

theorem lhs_lTensor_sub (f₁ f₂ : E →L[𝕜] F) :
    (f₁ - f₂).lTensor G = f₁.lTensor G - f₂.lTensor G := by ext; simp

end ContinuousLinearMap
