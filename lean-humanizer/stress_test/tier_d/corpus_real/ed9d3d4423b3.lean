import Mathlib.RingTheory.PowerSeries.Order

noncomputable section
open Finset (antidiagonal mem_antidiagonal)
namespace PowerSeries
open Finsupp (single)
variable {R : Type*}
section OrderBasic
variable [Semiring R] {φ : R⟦X⟧}

theorem lhs_exists_coeff_ne_zero_iff_ne_zero : (∃ n : ℕ, coeff n φ ≠ 0) ↔ φ ≠ 0 := by
  contrapose!
  simp

end OrderBasic
end PowerSeries
end
