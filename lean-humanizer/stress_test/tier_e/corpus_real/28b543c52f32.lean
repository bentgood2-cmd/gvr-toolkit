import Mathlib.Data.Nat.PrimeFin

open Finset
namespace Nat
variable {a b k m n p : ℕ}

theorem lhs_primeFactors_one : primeFactors 1 = ∅ := by
  ext
  simpa using Prime.ne_one

end Nat
