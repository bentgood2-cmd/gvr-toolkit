import Mathlib.Analysis.Complex.ValueDistribution.CharacteristicFunction

open scoped Finset
open Filter Real Set
namespace ValueDistribution
variable
  {E : Type*} [NormedAddCommGroup E] [NormedSpace ℂ E]
  {f g : ℂ → E} {a : WithTop E}

theorem lhs_isBigO_characteristic_sub_characteristic_const_mul {f : ℂ → ℂ} {s : ℂ}
    (hf : Meromorphic f) (hs : s ≠ 0) :
    (characteristic f ⊤ - characteristic (s • f) ⊤) =O[atTop] (1 : ℝ → ℝ) := by
  unfold characteristic
  rw [logCounting_const_smul_top hs]
  ring_nf
  apply isBigO_proximity_top_sub_proximity_const_smul_top hf hs

end ValueDistribution
