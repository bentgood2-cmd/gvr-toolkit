import Mathlib.MeasureTheory.Function.L1Space.HasFiniteIntegral

noncomputable section
open ENNReal MeasureTheory NNReal
open scoped Topology
open Set Filter TopologicalSpace ENNReal MeasureTheory
variable {α β γ ε ε' ε'' : Type*} {m : MeasurableSpace α} {μ ν : Measure α}
variable [NormedAddCommGroup β] [NormedAddCommGroup γ] [ENorm ε] [ENorm ε']
  [TopologicalSpace ε''] [ESeminormedAddMonoid ε'']
namespace MeasureTheory

theorem HasFiniteIntegral.lhs_mono_nonneg [Lattice β] [HasSolidNorm β] [AddLeftMono β] {f g : α → β}
    (hg : HasFiniteIntegral g μ) (hnonneg : ∀ᵐ a ∂μ, 0 ≤ f a) (h : ∀ᵐ a ∂μ, f a ≤ g a) :
    HasFiniteIntegral f μ := by
  refine HasFiniteIntegral.mono hg ?_
  filter_upwards [hnonneg, h] with a hn ha
  apply norm_le_norm_of_abs_le_abs
  rwa [abs_of_nonneg hn, abs_of_nonneg (hn.trans ha)]

end MeasureTheory
end
