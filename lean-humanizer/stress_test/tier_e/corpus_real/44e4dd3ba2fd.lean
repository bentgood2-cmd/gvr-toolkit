import Mathlib.MeasureTheory.Integral.Lebesgue.Basic

open Set hiding restrict restrict_apply
open Filter ENNReal Topology NNReal
namespace MeasureTheory
local infixr:25 " →ₛ " => SimpleFunc
variable {α β γ : Type*}
open SimpleFunc
variable {m : MeasurableSpace α} {μ ν : Measure α} {s : Set α}
section
end

theorem lhs_lintegral_indicator_le (f : α → ℝ≥0∞) (s : Set α) :
    ∫⁻ a, s.indicator f a ∂μ ≤ ∫⁻ a in s, f a ∂μ := by
  simp only [lintegral]
  apply iSup_le (fun g ↦ (iSup_le (fun hg ↦ ?_)))
  have : g ≤ f := hg.trans (indicator_le_self s f)
  refine le_iSup_of_le g (le_iSup_of_le this (le_of_eq ?_))
  rw [lintegral_restrict, SimpleFunc.lintegral]
  congr with t
  by_cases H : t = 0
  · simp [H]
  congr with x
  simp only [mem_preimage, mem_singleton_iff, mem_inter_iff, iff_self_and]
  rintro rfl
  contrapose H
  simpa [H] using hg x

end MeasureTheory
