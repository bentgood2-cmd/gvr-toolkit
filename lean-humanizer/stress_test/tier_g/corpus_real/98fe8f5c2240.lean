import Mathlib.MeasureTheory.Integral.SetToL1.Function

set_option doc.verso true
set_option doc.verso.suggestions false
noncomputable section
open scoped Topology
open Set Filter ENNReal
namespace MeasureTheory
variable {α E F 𝕜 : Type*} [NormedAddCommGroup E] [NormedSpace ℝ E]
  [NormedAddCommGroup F] [NormedSpace ℝ F] {m : MeasurableSpace α} {μ : Measure α}
section Function
variable {T T' T'' : Set α → E →L[ℝ] F} {C C' C'' : ℝ} {f g : α → E}
variable (μ T)
variable {μ T}

theorem lhs_setToFun_sub (hT : DominatedFinMeasAdditive μ T C) (hf : Integrable f μ)
    (hg : Integrable g μ) : setToFun μ T hT (f - g) = setToFun μ T hT f - setToFun μ T hT g := by
  rw [sub_eq_add_neg, sub_eq_add_neg, setToFun_add hT hf hg.neg, setToFun_neg hT g]

end Function
end MeasureTheory
end
