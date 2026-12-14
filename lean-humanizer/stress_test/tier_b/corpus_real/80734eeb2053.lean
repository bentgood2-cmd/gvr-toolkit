import Mathlib.MeasureTheory.Measure.Tilted

open Real
open scoped ENNReal NNReal
namespace MeasureTheory
variable {α : Type*} {mα : MeasurableSpace α} {μ : Measure α} {f : α → ℝ}
section lintegral
end lintegral
section integral
variable {E : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
end integral

theorem lhs_tilted_comm (hf : Integrable (fun x ↦ exp (f x)) μ) {g : α → ℝ}
    (hg : Integrable (fun x ↦ exp (g x)) μ) :
    (μ.tilted f).tilted g = (μ.tilted g).tilted f := by
  rw [tilted_tilted hf, add_comm, tilted_tilted hg]

end MeasureTheory
