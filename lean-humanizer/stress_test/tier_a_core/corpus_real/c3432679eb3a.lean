import Init.Data.BitVec.Lemmas

open Std
set_option linter.missingDocs true
namespace BitVec

theorem lhs_two_pow_dvd_mul_mod {a s w : Nat} (hs : s ≤ w) : 2 ^ s ∣ (a * 2 ^ s) % 2 ^ w := by
  rw [Nat.dvd_mod_iff (Nat.pow_dvd_pow 2 hs)]
  exact Nat.dvd_mul_left _ _

end BitVec
