import Mathlib.Data.Nat.Bitwise

open Function
namespace Nat
section
variable {f : Bool → Bool → Bool}

theorem lhs_bit_mod_two_eq_zero_iff (a x) :
    bit a x % 2 = 0 ↔ !a := by
  simp

end
end Nat
