import Mathlib.MeasureTheory.VectorMeasure.Prod

open Filter Function MeasureTheory Set TopologicalSpace
open scoped ENNReal NNReal Finset Topology
variable {ι X Y E F G H I J : Type*} {mX : MeasurableSpace X} {mY : MeasurableSpace Y}
  [NormedAddCommGroup E] [NormedSpace ℝ E]
  [NormedAddCommGroup F] [NormedSpace ℝ F]
  [NormedAddCommGroup G] [NormedSpace ℝ G]
  [NormedAddCommGroup H] [NormedSpace ℝ H]
  [NormedAddCommGroup I] [NormedSpace ℝ I]
  [NormedAddCommGroup J] [NormedSpace ℝ J]
  {μ : VectorMeasure X E} {ν : VectorMeasure Y F} {B : E →L[ℝ] F →L[ℝ] G}
namespace MeasureTheory.VectorMeasure

theorem lhs_continuous_integral_integral {B : G →L[ℝ] F →L[ℝ] H} {C : H →L[ℝ] E →L[ℝ] I}
    [SFinite ν.variation] [SFinite μ.variation] :
    Continuous fun f : X × Y →₁[μ.variation.prod ν.variation] G ↦
      ∫ᵛ x, (∫ᵛ y, f (x, y) ∂[B; ν]) ∂[C; μ] := by
  apply continuous_iff_continuousAt.2 (fun g ↦ ?_)
  apply tendsto_integral_of_L1
  · exact (Integrable.integral_vectorMeasure_prod_left (L1.integrable_coeFn g)).aestronglyMeasurable
  · filter_upwards with h
    exact Integrable.integral_vectorMeasure_prod_left (L1.integrable_coeFn h)
  simp_rw [← lintegral_fn_integral_sub _ (L1.integrable_coeFn _) (L1.integrable_coeFn g)]
  apply tendsto_of_tendsto_of_tendsto_of_le_of_le tendsto_const_nhds _ (fun i ↦ zero_le) _
    (h := fun i ↦ ∫⁻ x, ‖B‖ₑ * ∫⁻ y,
      ‖i (x, y) - g (x, y)‖ₑ ∂ν.variation ∂μ.variation); swap
  · exact fun i ↦ lintegral_mono fun x ↦ eNorm_integral_le_lintegral_eNorm
  have A (i : X × Y →₁[μ.variation.prod ν.variation] G) : Measurable fun z ↦ ‖i z - g z‖ₑ :=
    ((Lp.stronglyMeasurable i).sub (Lp.stronglyMeasurable g)).eNorm
  simp_rw [lintegral_const_mul' ‖B‖ₑ _ (by simp),
    ← lintegral_prod _ (A _).aemeasurable, ← L1.ofReal_norm_sub_eq_lintegral, ofReal_norm]
  suffices Tendsto (fun i ↦ ‖B‖ₑ * ‖i - g‖ₑ) (𝓝 g) (𝓝 (‖B‖ₑ * 0)) by simpa
  apply ENNReal.Tendsto.const_mul _ (by simp)
  rw [← tendsto_iff_eNorm_sub_tendsto_zero]
  exact tendsto_id

end MeasureTheory.VectorMeasure
