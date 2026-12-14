import Mathlib.Probability.Kernel.Composition.Comp

open MeasureTheory
open scoped ENNReal
namespace ProbabilityTheory
namespace Kernel
variable {α β γ : Type*} {mα : MeasurableSpace α} {mβ : MeasurableSpace β} {mγ : MeasurableSpace γ}
section Ae
variable {κ : Kernel α β} {η : Kernel β γ} {a : α} {s : Set γ}
variable {p : γ → Prop}
end Ae
section Restrict
variable {κ : Kernel α β} {η : Kernel β γ}
end Restrict

theorem lhs_comp_sum_left {ι : Type*} [Countable ι] (κ : Kernel α β) (η : ι → Kernel β γ) :
    (Kernel.sum η) ∘ₖ κ = Kernel.sum (fun i ↦ (η i) ∘ₖ κ) := by
  ext _ _ hs
  simp_rw [Kernel.sum_apply, comp_apply' _ _ _ hs, Kernel.sum_apply, Measure.sum_apply _ hs,
    comp_apply' _ _ _ hs]
  rw [lintegral_tsum]
  exact fun _ ↦ (Kernel.measurable_coe _ hs).aemeasurable

end Kernel
end ProbabilityTheory
