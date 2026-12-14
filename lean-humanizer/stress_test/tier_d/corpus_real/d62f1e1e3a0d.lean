import Mathlib.Basic.ENNReal.Holder

namespace ENNReal
namespace HolderTriple
variable (p q r : ℝ≥0∞) [HolderTriple p q r]

theorem lhs_inv_sub_inv_eq_inv_p (hq : q ≠ 0) : r⁻¹ - q⁻¹ = p⁻¹ := by
  obtain (rfl | hr) := eq_zero_or_pos r
  · suffices p = 0 by simpa [this]
    by_contra! hp
    have := calc
      0⁻¹ = p⁻¹ + q⁻¹ := inv_eq p q 0
      _ < ⊤ + ⊤ := by simp [hp, hq, pos_iff_ne_zero]
      _ = ⊤ := by simp
    simp_all
  · exact inv_sub_inv_eq_inv p q hr.ne'

end HolderTriple
end ENNReal
