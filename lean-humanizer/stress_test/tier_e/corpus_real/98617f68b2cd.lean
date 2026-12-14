import Mathlib.MeasureTheory.Integral.CircleIntegral

variable {E : Type*} [NormedAddCommGroup E]
noncomputable section
open scoped Real NNReal Interval Pointwise Topology
open Complex MeasureTheory TopologicalSpace Metric Function Set Filter Asymptotics
namespace CircleIntegrable
variable {f g : ℂ → E} {c : ℂ} {R : ℝ}
variable
  {𝕜 F : Type*} [NormedRing 𝕜] [NormedAddCommGroup F] [Module 𝕜 F] [IsBoundedSMul 𝕜 F]
end CircleIntegrable

theorem lhs_circleIntegrable_neg_radius {c : ℂ} {R : ℝ} {f : ℂ → E} :
    CircleIntegrable f c (-R) ↔ CircleIntegrable f c R := by
  unfold CircleIntegrable
  rw [intervalIntegrable_congr (f := fun θ ↦ f (circleMap c (-R) θ))
    (g := fun θ ↦ (f ∘ (circleMap c R)) (θ + π)) (fun _ _ ↦ by simp [circleMap_neg_radius]),
    IntervalIntegrable.comp_add_right_iff (c := π), add_comm (2 * π) π]
  simpa using! ((periodic_circleMap c R).comp f).intervalIntegrable_iff (t₂ := 0)

end
