import Mathlib.NumberTheory.ArithmeticFunction.VonMangoldt

namespace ArithmeticFunction
open Finset Nat
open scoped ArithmeticFunction
open scoped zeta Moebius

theorem lhs_moebius_mul_log_eq_vonMangoldt : (μ : ArithmeticFunction ℝ) * log = Λ := by
  rw [mul_comm]; simp

end ArithmeticFunction
