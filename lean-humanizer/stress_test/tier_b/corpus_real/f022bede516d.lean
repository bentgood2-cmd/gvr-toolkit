import Mathlib.Probability.Kernel.MeasurableLIntegral

open MeasureTheory ProbabilityTheory Function Set
open scoped MeasureTheory ENNReal Topology
variable {α β γ : Type*} {mα : MeasurableSpace α} {mβ : MeasurableSpace β} {mγ : MeasurableSpace γ}
  {κ : Kernel α β} {η : Kernel (α × β) γ} {a : α}
namespace ProbabilityTheory
namespace Kernel
end Kernel
open ProbabilityTheory.Kernel
section Lintegral
variable [IsSFiniteKernel κ] [IsSFiniteKernel η]

theorem _root_.Measurable.lhs_lintegral_kernel_prod_left {f : β → α → ℝ≥0∞}
    (hf : Measurable (uncurry f)) : Measurable fun y => ∫⁻ x, f x y ∂κ y := by fun_prop

end Lintegral
end ProbabilityTheory
