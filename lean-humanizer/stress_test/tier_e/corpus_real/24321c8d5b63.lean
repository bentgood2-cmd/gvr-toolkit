import Mathlib.Analysis.Complex.ValueDistribution.Proximity.Basic

open scoped Finset
open Filter Metric Real Set
namespace ValueDistribution
variable
  {E : Type*} [NormedAddCommGroup E]
  {f g : ℂ → E} {a : WithTop E} {a₀ : E}
open Real

theorem lhs_proximity_inv {f : ℂ → ℂ} : proximity f⁻¹ ⊤ = proximity f 0 := by
  simp [proximity_zero, proximity_top]

end ValueDistribution
