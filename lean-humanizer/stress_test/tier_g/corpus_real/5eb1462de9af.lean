import Mathlib.Topology.ContinuousMap.Bounded.Basic

noncomputable section
open Topology Bornology NNReal
open scoped UniformConvergence
open Set Filter Metric Function
universe u v w
variable {F : Type*} {α : Type u} {β : Type v} {γ : Type w}
section
end
namespace BoundedContinuousFunction
section Basics
variable [TopologicalSpace α] [PseudoMetricSpace β] [PseudoMetricSpace γ]
variable {f g : α →ᵇ β} {x : α} {C : ℝ}
section Extend
variable {δ : Type*} [TopologicalSpace δ] [DiscreteTopology δ]
end Extend
end Basics
section One
variable [TopologicalSpace α] [PseudoMetricSpace β] [One β]
end One
section mul
variable {R : Type*} [TopologicalSpace α] [PseudoMetricSpace R]
end mul
section add
variable [TopologicalSpace α] [PseudoMetricSpace β]
variable {C : ℝ}
end add
section LipschitzAdd
variable [TopologicalSpace α] [PseudoMetricSpace β] [AddMonoid β] [LipschitzAdd β]
variable {x : α} {C : ℝ}
end LipschitzAdd
section sub
variable [TopologicalSpace α]
variable {R : Type*} [PseudoMetricSpace R] [Sub R] [BoundedSub R] [ContinuousSub R]
variable (f g : α →ᵇ R)
end sub
section casts
variable [TopologicalSpace α] {β : Type*} [PseudoMetricSpace β]
end casts
section IsBoundedSMul
variable {𝕜 : Type*} [PseudoMetricSpace 𝕜] [TopologicalSpace α] [PseudoMetricSpace β]
section SMul
variable [Zero 𝕜] [Zero β] [SMul 𝕜 β] [IsBoundedSMul 𝕜 β]
end SMul
section MulAction
variable [MonoidWithZero 𝕜] [Zero β] [MulAction 𝕜 β] [IsBoundedSMul 𝕜 β]
end MulAction
section DistribMulAction
variable [MonoidWithZero 𝕜] [AddMonoid β] [DistribMulAction 𝕜 β] [IsBoundedSMul 𝕜 β]
variable [BoundedAdd β] [ContinuousAdd β]
end DistribMulAction
section Module
variable [Semiring 𝕜] [AddCommMonoid β] [Module 𝕜 β] [IsBoundedSMul 𝕜 β]
variable {f : α →ᵇ β} {x : α} {C : ℝ}
variable [BoundedAdd β] [ContinuousAdd β]
variable (𝕜)
variable (α β)
end Module
end IsBoundedSMul

theorem NNReal.lhs_upper_bound {α : Type*} [TopologicalSpace α] (f : α →ᵇ ℝ≥0) (x : α) :
    f x ≤ nndist f 0 := by
  have key : nndist (f x) ((0 : α →ᵇ ℝ≥0) x) ≤ nndist f 0 := @dist_coe_le_dist α ℝ≥0 _ _ f 0 x
  rwa [zero_apply, NNReal.nndist_zero_eq_val' (f x)] at key

end BoundedContinuousFunction
end
