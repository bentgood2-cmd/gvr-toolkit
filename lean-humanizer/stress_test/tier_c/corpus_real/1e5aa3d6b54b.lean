import Mathlib.Analysis.Normed.Group.Basic

variable {𝓕 α ι E F G : Type*}
open Filter Function Metric Bornology
open ENNReal Filter NNReal Pointwise
open scoped Uniformity Topology
section SeminormedGroup
variable [SeminormedGroup E] [SeminormedGroup F] [SeminormedGroup G] {s : Set E}
  {a a₁ a₂ b c d : E} {r r₁ r₂ : ℝ}
variable (E)
variable {E}
open Finset
variable [FunLike 𝓕 E F]
section NNNorm
end NNNorm
section ENorm
end ENorm
section ESeminormedMonoid
variable {E : Type*} [TopologicalSpace E] [ESeminormedMonoid E]
end ESeminormedMonoid
section ENormedMonoid
variable {E : Type*} [TopologicalSpace E] [ENormedMonoid E]
end ENormedMonoid
end SeminormedGroup
section Induced
variable (E F)
variable [FunLike 𝓕 E F]
end Induced
section SeminormedCommGroup
variable [SeminormedCommGroup E] [SeminormedCommGroup F] {a b : E} {r : ℝ}
variable {ε : Type*} [TopologicalSpace ε] [ESeminormedCommMonoid ε]

theorem lhs_mem_ball_iff_norm_p_p : b ∈ ball a r ↔ ‖b / a‖ < r := by
  rw [mem_ball, dist_eq_norm_div]

end SeminormedCommGroup
