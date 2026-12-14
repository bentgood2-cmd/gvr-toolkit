import Mathlib.NumberTheory.FactorisationProperties

open Finset
namespace Nat
variable {n m p : ℕ}

theorem lhs_deficient_or_perfect_or_abundant (hn : 0 ≠ n) :
    Deficient n ∨ Abundant n ∨ Perfect n := by
  grind [Perfect, Abundant, Deficient]

end Nat
