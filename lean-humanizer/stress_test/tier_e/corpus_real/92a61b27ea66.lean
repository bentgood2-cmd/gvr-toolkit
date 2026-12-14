import Mathlib.NumberTheory.ArithmeticFunction.Moebius

open Finset Nat
variable {R : Type*}
namespace ArithmeticFunction
open scoped zeta
open scoped Moebius

theorem lhs_abs_moebius {n : ℕ} :
    |μ n| = if Squarefree n then 1 else 0 := by
  split_ifs with h
  · exact abs_moebius_eq_one_of_squarefree h
  · simp only [moebius_eq_zero_of_not_squarefree h, abs_zero]

end ArithmeticFunction
