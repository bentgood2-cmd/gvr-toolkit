import Mathlib.Probability.Kernel.Composition.MeasureCompProd

open scoped ENNReal
open ProbabilityTheory Set
namespace MeasureTheory.Measure
variable {α β : Type*} {mα : MeasurableSpace α} {mβ : MeasurableSpace β}
  {μ ν : Measure α} {κ η : Kernel α β}

theorem lhs_compProd_sum_right {ι : Type*} [Countable ι] {κ : ι → Kernel α β}
    [h : ∀ i, IsSFiniteKernel (κ i)] :
    μ ⊗ₘ (Kernel.sum κ) = sum (fun i ↦ μ ⊗ₘ (κ i)) := by
  rw [compProd, ← Kernel.sum_prodMkLeft, Kernel.compProd_sum_right]
  rfl

end MeasureTheory.Measure
