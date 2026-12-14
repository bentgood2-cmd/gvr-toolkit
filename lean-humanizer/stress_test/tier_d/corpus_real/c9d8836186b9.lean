import Mathlib.Analysis.SpecialFunctions.BinaryEntropy

namespace Real
variable {q : ℕ} {p : ℝ}

theorem lhs_binEntropy_eq_log_two : binEntropy p = log 2 ↔ p = 2⁻¹ := by
  rw [← binEntropy_le_log_two.not_lt_iff_eq, binEntropy_lt_log_two, not_ne_iff]

end Real
