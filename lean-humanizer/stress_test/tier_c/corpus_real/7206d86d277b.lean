import Mathlib.Analysis.CStarAlgebra.ContinuousFunctionalCalculus.Range

open Topology
open scoped CStarAlgebra
section Unital
section RCLike
variable (𝕜 : Type*) {A : Type*} {p : A → Prop} [RCLike 𝕜] [Ring A] [StarRing A] [Algebra 𝕜 A]
variable [TopologicalSpace A] [StarModule 𝕜 A]
open StarAlgebra
section ClosedEmbedding
variable [ClosedEmbeddingContinuousFunctionalCalculus 𝕜 A p]
variable [IsTopologicalRing A] [ContinuousStar A]
end ClosedEmbedding
variable [ContinuousFunctionalCalculus 𝕜 A p]
variable [IsTopologicalRing A] [ContinuousStar A]
variable {𝕜}
end RCLike
open scoped NNReal
variable {A : Type*} [Ring A] [StarRing A] [Algebra ℝ A] [TopologicalSpace A]
variable [IsTopologicalRing A]
variable [T2Space A] [PartialOrder A] [NonnegSpectrumClass ℝ A] [StarOrderedRing A]
variable [ContinuousStar A] [StarModule ℝ A]
end Unital
section NonUnital
section RCLike
variable (𝕜 : Type*) {A : Type*} {p : A → Prop} [RCLike 𝕜] [NonUnitalRing A] [StarRing A]
variable [Module 𝕜 A] [IsScalarTower 𝕜 A A] [SMulCommClass 𝕜 A A] [TopologicalSpace A]
variable [ContinuousConstSMul 𝕜 A] [StarModule 𝕜 A] [IsTopologicalRing A] [ContinuousStar A]
open NonUnitalStarAlgebra
section ClosedEmbedding
variable [NonUnitalClosedEmbeddingContinuousFunctionalCalculus 𝕜 A p]
end ClosedEmbedding
variable [NonUnitalContinuousFunctionalCalculus 𝕜 A p]

theorem lhs_range_cfcₙ_subset {a : A} (ha : p a) : Set.range (cfcₙ (R := 𝕜) · a) ⊆ elemental 𝕜 a := by
  grw [range_cfcₙ_eq_range_cfcₙHom 𝕜 ha, range_cfcₙHom_le 𝕜 ha]

end RCLike
end NonUnital
