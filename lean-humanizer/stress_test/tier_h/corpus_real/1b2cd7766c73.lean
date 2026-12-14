import Mathlib.NumberTheory.LegendreSymbol.JacobiSymbol

section Jacobi
open Nat ZMod
open scoped NumberTheorySymbols
namespace jacobiSym

theorem lhs_sq_one_p {a : ℤ} {b : ℕ} (h : a.gcd b = 1) : J(a ^ 2 | b) = 1 := by rw [pow_left, sq_one h]

end jacobiSym
end Jacobi
