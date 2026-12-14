import Mathlib.Data.Nat.Factorization.Defs

open Nat Finset List Finsupp
namespace Nat
variable {a b n p : ℕ}

theorem lhs_factorization_one : factorization 1 = 0 := by ext; simp [factorization]

end Nat
