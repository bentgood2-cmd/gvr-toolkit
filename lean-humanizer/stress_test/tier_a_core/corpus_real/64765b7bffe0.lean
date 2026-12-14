import Init.Data.Rat.Lemmas

namespace Rat

theorem lhs_zpow_add_one {q : Rat} (hq : q ≠ 0) (m : Int) :
    q ^ (m + 1) = q ^ m * q := by
  rcases m with _ | (_ | m)
  · apply Rat.pow_succ
  · simp [Rat.zpow_neg, Rat.inv_mul_cancel _ hq]
  · change q ^ (-(m + 1 : Nat) : Int) = q ^ (-(m + 2 : Nat) : Int) * q
    simp only [Rat.zpow_neg, Rat.zpow_natCast, Rat.pow_succ, Rat.inv_mul_rev]
    rw [Rat.mul_comm (_ * _), ← Rat.mul_assoc, Rat.mul_inv_cancel _ hq, Rat.one_mul]

end Rat
