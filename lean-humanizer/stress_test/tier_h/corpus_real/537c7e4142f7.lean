import Mathlib.NumberTheory.LegendreSymbol.JacobiSymbol

section Jacobi
open Nat ZMod
open scoped NumberTheorySymbols
namespace jacobiSym

theorem lhs_pow_right (a : ℤ) (b e : ℕ) : J(a | b ^ e) = J(a | b) ^ e := by
  induction e with
  | zero => rw [Nat.pow_zero, _root_.pow_zero, one_right]
  | succ e ih =>
    rcases eq_zero_or_neZero b with hb | _
    · rw [hb, zero_pow e.succ_ne_zero, zero_right, one_pow]
    · rw [_root_.pow_succ, _root_.pow_succ, mul_right, ih]

end jacobiSym
end Jacobi
