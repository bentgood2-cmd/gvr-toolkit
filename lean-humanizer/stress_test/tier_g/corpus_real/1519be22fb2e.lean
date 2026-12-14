import Mathlib.Probability.Kernel.Invariance

open MeasureTheory
open scoped MeasureTheory ENNReal ProbabilityTheory
namespace ProbabilityTheory
variable {α : Type*} {mα : MeasurableSpace α}
namespace Kernel
variable {κ η : Kernel α α} {μ : Measure α}

theorem Invariant.lhs_comp (hκ : Invariant κ μ) (hη : Invariant η μ) :
    Invariant (κ ∘ₖ η) μ := by
  rw [Invariant, ← Measure.comp_assoc, hη, hκ]

end Kernel
end ProbabilityTheory
