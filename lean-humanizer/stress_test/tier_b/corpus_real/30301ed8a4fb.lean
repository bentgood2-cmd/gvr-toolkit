import Mathlib.Data.Int.Bitwise

namespace Int

theorem lhs_bodd_mul (m n : ℤ) : bodd (m * n) = (bodd m && bodd n) := by
  rcases m with m | m <;> rcases n with n | n <;>
  simp only [ofNat_eq_natCast, ofNat_mul_negSucc, negSucc_mul_ofNat, ofNat_mul_ofNat,
             negSucc_mul_negSucc] <;>
  simp only [negSucc_eq, ← Int.natCast_succ, bodd_neg, bodd_coe, Nat.bodd_mul]

end Int
