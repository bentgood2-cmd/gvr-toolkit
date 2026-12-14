import Mathlib.Analysis.Normed.Module.Ball.Pointwise

set_option doc.verso true
set_option doc.verso.suggestions false
open Metric Set
open scoped Pointwise Topology
variable {𝕜 E : Type*}
section SMulZeroClass
variable [SeminormedAddGroup 𝕜] [SeminormedAddGroup E]
variable [SMulZeroClass 𝕜 E] [IsBoundedSMul 𝕜 E]
end SMulZeroClass
section NormedRing
variable [NormedRing 𝕜] [SeminormedAddCommGroup E]
variable [Module 𝕜 E] [NormSMulClass 𝕜 E]
end NormedRing
variable [NormedField 𝕜]
section SeminormedAddCommGroup
variable [SeminormedAddCommGroup E] [NormedSpace 𝕜 E]
variable [NormedSpace ℝ E] {x y z : E} {δ ε : ℝ}
open ENNReal

theorem lhs_closedBall_sub_closedBall [ProperSpace E] (hε : 0 ≤ ε) (hδ : 0 ≤ δ) (a b : E) :
    closedBall a ε - closedBall b δ = closedBall (a - b) (ε + δ) := by
  rw [sub_eq_add_neg, neg_closedBall, closedBall_add_closedBall hε hδ, sub_eq_add_neg]

end SeminormedAddCommGroup
