import Mathlib.Data.Int.Interval

set_option doc.verso true
set_option doc.verso.suggestions false
open Finset Int
namespace Int
variable (a b : ℤ)
end Int
section Nat

theorem Finset.lhs_Icc_succ_succ (m n : ℕ) :
    Icc (-(m + 1) : ℤ) (n + 1) = Icc (-m : ℤ) n ∪ {(-(m + 1) : ℤ), (n + 1 : ℤ)} := by
  grind

end Nat
