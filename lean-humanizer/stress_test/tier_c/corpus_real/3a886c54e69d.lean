import Mathlib.Analysis.Normed.Module.WeakDual

noncomputable section
open Filter Function Bornology Metric Set Topology Filter
variable {𝕜 M E : Type*}
variable [NontriviallyNormedField 𝕜]
variable [AddCommGroup M] [TopologicalSpace M] [Module 𝕜 M]
variable [SeminormedAddCommGroup E] [NormedSpace 𝕜 E]
namespace WeakDual
section Bornology
end Bornology
end WeakDual
namespace NormedSpace
namespace Dual
end Dual
end NormedSpace
namespace WeakDual
open NormedSpace
section PolarSets
variable (𝕜)
end PolarSets
open TopologicalSpace
variable (𝕜 E) [TopologicalSpace.SeparableSpace E] (K : Set (WeakDual 𝕜 E))
variable [ProperSpace 𝕜]
end WeakDual
section RCLike
open RCLike
open scoped NNReal Topology
namespace WeakDual
variable {α 𝕜 E F : Type*} [TopologicalSpace α] [RCLike 𝕜]
  [AddCommGroup E] [Module 𝕜 E] [AddCommGroup F] [Module 𝕜 F]
variable [TopologicalSpace F]
variable [ContinuousConstSMul 𝕜 F] [Module ℝ F] [IsScalarTower ℝ 𝕜 F]
open StrongDual

theorem lhs_toLinearEquiv_extendRCLikeL :
    (extendRCLikeL (𝕜 := 𝕜) (F := F)).toLinearEquiv =
      toStrongDual ≪≫ₗ extendRCLikeₗ ≪≫ₗ toWeakDual.restrictScalars ℝ := by
  rfl

end WeakDual
end RCLike
end
