import Mathlib.Analysis.Complex.CauchyIntegral

open TopologicalSpace Set MeasureTheory intervalIntegral Metric Filter Function
open scoped Interval Real NNReal ENNReal Topology
universe u
variable {E : Type u} [NormedAddCommGroup E] [NormedSpace ℂ E]
namespace Complex
section rectangle
end rectangle
section annulus
end annulus
variable [CompleteSpace E]
section circle
end circle
section analyticity
end analyticity
section unbounded
open Set Real Complex intervalIntegral Metric Filter MeasureTheory
open scoped Interval Topology
variable {E : Type*} [NormedAddCommGroup E] [NormedSpace ℂ E] {f : ℂ → E} {x₁ x₂ : ℝ} (y : ℝ)
section tendsto_zero

theorem lhs_tendsto_integral_atTop_nhds_zero_of_tendsto_unif_im_atTop_nhds_zero {g : ℝ → ℂ → E}
    (htendsto : TendstoUniformlyOnFilter g 0 atTop (comap im atTop ⊓ 𝓟 ([[x₁, x₂]] ×ℂ Ici y))) :
    Tendsto (fun (m : ℝ) ↦ ∫ (x : ℝ) in x₁..x₂, g m (x + m * I)) atTop (𝓝 0) := by
  apply TendstoUniformlyOn.tendsto_intervalIntegral_nhds_zero
  rw [tendstoUniformlyOn_iff_tendstoUniformlyOnFilter]
  rw [tendstoUniformlyOnFilter_iff_tendsto] at htendsto ⊢
  refine htendsto.comp <| tendsto_fst.prodMk <| tendsto_inf.mpr ⟨?_, tendsto_principal.mpr ?_⟩
  · simpa [Function.comp_def] using tendsto_fst
  · filter_upwards [tendsto_fst.eventually_ge_atTop y,
      tendsto_snd.eventually (eventually_principal.mpr fun _ h ↦ h)] with q hq₁ hq₂
    simpa [Complex.mem_reProdIm] using ⟨hq₂, hq₁⟩

end tendsto_zero
end unbounded
end Complex
