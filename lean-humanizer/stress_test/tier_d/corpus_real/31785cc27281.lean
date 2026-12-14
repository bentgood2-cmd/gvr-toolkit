import Mathlib.Probability.Martingale.Centering

open Filter
open scoped NNReal ENNReal MeasureTheory ProbabilityTheory
namespace MeasureTheory
variable {Ω E : Type*} {m0 : MeasurableSpace Ω} {μ : Measure Ω} [NormedAddCommGroup E]
  [NormedSpace ℝ E] {f g : ℕ → Ω → E} {ℱ : Filtration ℕ m0}

theorem lhs_predictablePart_add_one (n : ℕ) :
    predictablePart f ℱ μ (n + 1) =
      predictablePart f ℱ μ n + μ[f (n + 1) - f n | ℱ n] := by
  simp [predictablePart, Finset.sum_range_add]

end MeasureTheory
