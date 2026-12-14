import Mathlib.Analysis.SpecialFunctions.Trigonometric.Cotangent

set_option doc.verso true
set_option doc.verso.suggestions false
open Real Complex
open scoped UpperHalfPlane
local notation "ℂ_ℤ" => integerComplement
local notation "ℍₒ" => UpperHalfPlane.upperHalfPlaneSet
section MittagLeffler
open Filter Function
open scoped Topology Nat Complex
variable {x : ℂ} {Z : Set ℂ}

theorem lhs_cotTerm_identity (hz : x ∈ ℂ_ℤ) (n : ℕ) :
    cotTerm x n = 2 * x * (1 / ((x + (n + 1)) * (x - (n + 1)))) := by
  simp only [cotTerm]
  rw [one_div_add_one_div]
  · ring
  · simpa [sub_eq_add_neg] using integerComplement_add_ne_zero hz (-(n + 1) : ℤ)
  · simpa using (integerComplement_add_ne_zero hz ((n : ℤ) + 1))

end MittagLeffler
