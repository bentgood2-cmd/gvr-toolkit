import Mathlib.Topology.ContinuousMap.CompactlySupported

variable {F α β γ : Type*} [TopologicalSpace α]
open scoped CompactlySupported
section
end
namespace CompactlySupportedContinuousMap
section Basics
variable [TopologicalSpace β] [Zero β]
variable {γ : Type*} [TopologicalSpace γ] [Zero γ]
end Basics
section AlgebraicStructure
variable [TopologicalSpace β] (x : α)
section AddMonoid
end AddMonoid
section AddGroup
variable [AddGroup β] [IsTopologicalAddGroup β] (f g : C_c(α, β))
end AddGroup
end AlgebraicStructure
section Star
variable [TopologicalSpace β] [AddMonoid β] [StarAddMonoid β] [ContinuousStar β]
end Star
section StarModule
variable {𝕜 : Type*} [Zero 𝕜] [Star 𝕜] [AddMonoid β] [StarAddMonoid β] [TopologicalSpace β]
  [ContinuousStar β] [SMulWithZero 𝕜 β] [ContinuousConstSMul 𝕜 β] [StarModule 𝕜 β]
end StarModule
section StarRing
variable [NonUnitalSemiring β] [StarRing β] [TopologicalSpace β] [ContinuousStar β]
  [IsTopologicalSemiring β]
end StarRing
section PartialOrder
variable {β : Type*} [TopologicalSpace β] [Zero β] [PartialOrder β]
end PartialOrder
section SemilatticeSup
variable [SemilatticeSup β] [Zero β] [TopologicalSpace β] [ContinuousSup β]
end SemilatticeSup
section SemilatticeInf
variable [SemilatticeInf β] [Zero β] [TopologicalSpace β] [ContinuousInf β]
end SemilatticeInf
section Lattice
variable [TopologicalSpace β]
end Lattice
section IsOrderedAddMonoid
variable [TopologicalSpace β] [AddCommMonoid β] [ContinuousAdd β]
variable [PartialOrder β] [IsOrderedAddMonoid β]
end IsOrderedAddMonoid
variable {δ : Type*} [TopologicalSpace β] [TopologicalSpace γ] [TopologicalSpace δ]
local notation α " →co " β => CocompactMap α β
section
variable [Zero δ]
end
end CompactlySupportedContinuousMap
namespace CompactlySupportedContinuousMapClass
section Basic
variable [Zero β] [TopologicalSpace β] [FunLike F α β] [CompactlySupportedContinuousMapClass F α β]
end Basic
section Uniform
variable [UniformSpace β] [UniformSpace γ] [Zero γ] [FunLike F β γ]
  [CompactlySupportedContinuousMapClass F β γ]
end Uniform
section ZeroAtInfty
variable [TopologicalSpace β] [TopologicalSpace γ] [Zero γ]
  [FunLike F β γ] [CompactlySupportedContinuousMapClass F β γ]
end ZeroAtInfty
end CompactlySupportedContinuousMapClass
section NonnegativePart
open NNReal
namespace CompactlySupportedContinuousMap

theorem lhs_toReal_add (f g : C_c(α, ℝ≥0)) : (f + g).toReal = f.toReal + g.toReal := by ext; simp

end CompactlySupportedContinuousMap
end NonnegativePart
