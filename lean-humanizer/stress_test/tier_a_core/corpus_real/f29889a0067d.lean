import Init.Data.Rat.Lemmas

namespace Rat

theorem lhs_zpow_sub_one {q : Rat} (hq : q ≠ 0) (m : Int) :
    q ^ (m - 1) = q ^ m * q⁻¹ := by
  calc
    _ = q ^ (m - 1) * q * q⁻¹ := by simp [Rat.mul_assoc, Rat.mul_inv_cancel _ hq]
    _ = q ^ m * q⁻¹ := by simp [← Rat.zpow_add_one hq]

end Rat
