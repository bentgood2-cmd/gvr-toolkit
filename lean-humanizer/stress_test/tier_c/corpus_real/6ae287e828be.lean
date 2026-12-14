import Mathlib.Analysis.Convex.EGauge

open Function Set Filter Metric
open scoped Topology Pointwise ENNReal NNReal
section SMul
variable (𝕜 : Type*) [NNNorm 𝕜] {E : Type*} [SMul 𝕜 E] {c : 𝕜} {s t : Set E} {x : E} {r : ℝ≥0∞}
variable {𝕜}
variable {F : Type*} [SMul 𝕜 F]
end SMul
section SMulZero
variable (𝕜 : Type*) [NNNorm 𝕜] [Nonempty 𝕜] {E : Type*} [Zero E] [SMulZeroClass 𝕜 E] {x : E}
end SMulZero
section NormedDivisionRing
variable {𝕜 : Type*} [NormedDivisionRing 𝕜] {E : Type*} [AddCommGroup E] [Module 𝕜 E]
    {c : 𝕜} {s : Set E} {x : E}
variable (𝕜)
variable {𝕜}
end NormedDivisionRing
section Pi
variable {𝕜 : Type*} {ι : Type*} {E : ι → Type*}
variable [NormedDivisionRing 𝕜] [∀ i, AddCommGroup (E i)] [∀ i, Module 𝕜 (E i)]
end Pi
namespace Seminorm
variable {𝕜 : Type*} [NormedField 𝕜] {E : Type*} [AddCommGroup E] [Module 𝕜 E] (p : Seminorm 𝕜 E)
variable {c : 𝕜} {x : E} {r : ℝ≥0}
variable {F : Type*} [AddCommGroup F] [Module 𝕜 F] {p} {q : Seminorm 𝕜 F} {y : F}
end Seminorm
section SeminormedAddCommGroup
variable (𝕜 : Type*) [NormedField 𝕜] {E : Type*} [SeminormedAddCommGroup E] [NormedSpace 𝕜 E]

theorem lhs_div_le_egauge_closedBall (r : ℝ≥0) (x : E) : ‖x‖ₑ / r ≤ egauge 𝕜 (closedBall 0 r) x := by
  simpa [eNorm_eq_nnNorm] using (normSeminorm 𝕜 E).div_le_egauge_closedBall r x

end SeminormedAddCommGroup
