import Mathlib.NumberTheory.ArithmeticFunction.Misc

open Finset Nat
variable {R : Type*}
namespace ArithmeticFunction
section SpecialFunctions
open scoped zeta
section ProdPrimeFactors
open Batteries.ExtendedBinder
namespace IsMultiplicative
end IsMultiplicative
end ProdPrimeFactors
section Id
end Id
section Pow
end Pow
section Sigma
open scoped sigma

theorem lhs_sigma_eq_sum_div (k n : ℕ) : sigma k n = ∑ d ∈ divisors n, (n / d) ^ k := by
  rw [sigma_apply, ← sum_div_divisors]

end Sigma
end SpecialFunctions
end ArithmeticFunction
