import Init.Data.Int.Pow

namespace Int

theorem lhs_pow_succ (m : Int) (n : Nat) : m ^ n.succ = m ^ n * m := by
  rcases m with _ | a
  · rfl
  · simp only [negSucc_pow, Nat.succ_mod_succ_eq_zero_iff, Nat.reduceAdd, ← Nat.mod_two_ne_zero,
      Nat.pow_succ, ofNat_eq_natCast, @negOfNat_eq (_ * _), ite_not, apply_ite (· * -[a+1]),
      ofNat_mul_negSucc, negOfNat_mul_negSucc]

end Int
