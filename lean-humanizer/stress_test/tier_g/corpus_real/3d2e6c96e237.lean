import Mathlib.SetTheory.Cardinal.Continuum

namespace Cardinal
universe u v
open Cardinal

theorem lhs_aleph_one_le_continuum : ℵ₁ ≤ 𝔠 := by
  rw [← succ_aleph0]
  exact Order.succ_le_of_lt aleph0_lt_continuum

end Cardinal
