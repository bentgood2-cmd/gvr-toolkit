import Init.Data.Dyadic.Basic

set_option linter.missingDocs true
open Nat
namespace Int
end Int
namespace Dyadic
end Dyadic
namespace Rat
open Dyadic
end Rat
namespace Dyadic

theorem lhs_blt_iff_toRat {x y : Dyadic} : blt x y ↔ x.toRat < y.toRat := by
  rcases x with _ | ⟨n₁, k₁, hn₁⟩ <;> rcases y with _ | ⟨n₂, k₂, hn₂⟩
  · decide
  · simp only [blt, decide_eq_true_eq, Dyadic.zero_eq, toRat_zero, toRat_ofOdd_eq_mul_two_pow,
      Rat.mul_pos_iff_of_pos_right (Rat.zpow_pos (by decide : (0 : Rat) < 2)), Rat.intCast_pos]
  · simp only [blt, decide_eq_true_eq, Dyadic.zero_eq, toRat_zero, toRat_ofOdd_eq_mul_two_pow,
      Rat.mul_neg_iff_of_pos_right (Rat.zpow_pos (by decide : (0 : Rat) < 2)), Rat.intCast_neg_iff]
  · simp only [blt, toRat_ofOdd_eq_mul_two_pow,
      ← Rat.div_lt_iff (Rat.zpow_pos (by decide : (0 : Rat) < 2)), Rat.div_def, ← Rat.zpow_neg,
      Int.neg_neg, Rat.mul_assoc, ne_eq, Rat.ofNat_eq_ofNat, reduceCtorEq, not_false_eq_true,
      ← Rat.zpow_add, Int.shiftLeft_eq]
    rw [Int.add_comm, Int.add_neg_eq_sub]
    split
    · simp [decide_eq_true_eq, ← Rat.intCast_lt_intCast, Rat.zpow_natCast, *]
    · simp only [decide_eq_true_eq, Int.negSucc_eq, *]
      rw [Rat.zpow_neg, ← Rat.div_def, Rat.div_lt_iff (Rat.zpow_pos (by decide))]
      simp [← Rat.intCast_lt_intCast, ← Rat.zpow_natCast, *]

end Dyadic
