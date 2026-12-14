import Mathlib.MeasureTheory.Integral.Lebesgue.Basic

open Set hiding restrict restrict_apply
open Filter ENNReal Topology NNReal
namespace MeasureTheory
local infixr:25 " →ₛ " => SimpleFunc
variable {α β γ : Type*}
open SimpleFunc
variable {m : MeasurableSpace α} {μ ν : Measure α} {s : Set α}

theorem lhs_le_iInf₂_lintegral {ι : Sort*} {ι' : ι → Sort*} (f : ∀ i, ι' i → α → ℝ≥0∞) :
    ∫⁻ a, ⨅ (i) (h : ι' i), f i h a ∂μ ≤ ⨅ (i) (h : ι' i), ∫⁻ a, f i h a ∂μ := by
  convert! (monotone_lintegral μ).map_iInf₂_le f with a
  simp only [iInf_apply]

end MeasureTheory
