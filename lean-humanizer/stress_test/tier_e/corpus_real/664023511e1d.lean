import Mathlib.MeasureTheory.Function.ConditionalExpectation.Basic

open TopologicalSpace MeasureTheory.Lp Filter
open scoped ENNReal Topology MeasureTheory
namespace MeasureTheory
  -- 𝕜 for ℝ or ℂ
  -- E for integrals on a Lp submodule
variable {α β E 𝕜 : Type*} [RCLike 𝕜] {m m₀ : MeasurableSpace α} {μ : Measure α} {f g : α → E}
  {s : Set α}
section NormedAddCommGroup
variable [NormedAddCommGroup E]
section NormedSpace
variable [NormedSpace ℝ E]

theorem lhs_condExp_of_not_sigmaFinite (hm : m ≤ m₀) (hμm_not : ¬SigmaFinite (μ.trim hm)) :
    μ[f | m] = 0 := by
  rw [condExp, dite_eq_left hm, dite_eq_right (fun h => hμm_not h.1)]

end NormedSpace
end NormedAddCommGroup
end MeasureTheory
