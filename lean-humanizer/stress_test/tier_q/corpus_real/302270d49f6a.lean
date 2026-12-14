import Mathlib.Combinatorics.Enumerative.Stirling

open Nat
namespace Nat

theorem lhs_stirlingFirst_succ_succ (n k : ℕ) :
    stirlingFirst (n + 1) (k + 1) = n * stirlingFirst n (k + 1) + stirlingFirst n k := by
  rfl

end Nat
