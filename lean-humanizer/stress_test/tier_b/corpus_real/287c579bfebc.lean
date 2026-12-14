import Mathlib.Tactic.Hessenberg.Charpoly

open Polynomial
namespace Mathlib.Tactic.Hessenberg
variable {R : Type*} [CommRing R] (n : ℕ) (H : Array R)
variable {n H}

theorem lhs_hessP_zero : hessP n H 0 = 1 := by
  simp only [hessP]

end Mathlib.Tactic.Hessenberg
