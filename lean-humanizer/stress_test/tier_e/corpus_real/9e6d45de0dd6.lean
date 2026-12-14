import Mathlib.Data.PNat.Prime

namespace Nat.Primes
end Nat.Primes
namespace PNat
open Nat
section Prime
end Prime
section Coprime

theorem Coprime.lhs_gcd_mul_left_cancel (m : ℕ+) {n k : ℕ+} :
    k.Coprime n → (k * m).gcd n = m.gcd n := by
  intro h; apply eq; simp only [gcd_coe, mul_coe]
  apply Nat.Coprime.gcd_mul_left_cancel; simpa

end Coprime
end PNat
