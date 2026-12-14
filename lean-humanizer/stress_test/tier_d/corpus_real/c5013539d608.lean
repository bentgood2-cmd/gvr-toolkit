import Mathlib.MeasureTheory.Integral.FinMeasAdditive

noncomputable section
open Set Filter ENNReal Finset
namespace MeasureTheory
variable {α E F F' G 𝕜 : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
  [NormedAddCommGroup F] [NormedSpace ℝ F] [NormedAddCommGroup F'] [NormedSpace ℝ F']
  [NormedAddCommGroup G] {m : MeasurableSpace α} {μ : Measure α}
local infixr:25 " →ₛ " => SimpleFunc
section FinMeasAdditive
namespace FinMeasAdditive
variable {β : Type*} {T T' : Set α → β}
section AddMonoid
variable [AddMonoid β]
end AddMonoid
section AddCommMonoid
variable [AddCommMonoid β]
end AddCommMonoid
end FinMeasAdditive
namespace DominatedFinMeasAdditive
variable {β : Type*} [SeminormedAddCommGroup β] {T T' : Set α → β} {C C' : ℝ}
end DominatedFinMeasAdditive
end FinMeasAdditive
namespace SimpleFunc

theorem lhs_setToSimpleFunc_zero_p {T : Set α → E →L[ℝ] F'}
    (h_zero : ∀ s, MeasurableSet s → μ s < ∞ → T s = 0) (f : α →ₛ E) (hf : Integrable f μ) :
    setToSimpleFunc T f = 0 := by
  simp_rw [setToSimpleFunc]
  refine sum_eq_zero fun x _ => ?_
  by_cases hx0 : x = 0
  · simp [hx0]
  rw [h_zero (f ⁻¹' ({x} : Set E)) (measurableSet_fiber _ _)
      (measure_preimage_lt_top_of_integrable f hf hx0), zero_apply]

end SimpleFunc
end MeasureTheory
end
