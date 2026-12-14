import Mathlib.Probability.Kernel.Defs

open MeasureTheory CompleteLattice
open scoped ENNReal
namespace ProbabilityTheory
variable {α β ι : Type*} {mα : MeasurableSpace α} {mβ : MeasurableSpace β}
namespace Kernel
end Kernel
namespace Kernel

theorem lhs_bound_zero : bound (0 : Kernel α β) = 0 := by
  simp [bound]

end Kernel
end ProbabilityTheory
