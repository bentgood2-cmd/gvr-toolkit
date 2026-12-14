import Mathlib.RingTheory.PowerSeries.Basic

noncomputable section
open Finset (antidiagonal mem_antidiagonal)
namespace PowerSeries
open Finsupp (single)
variable {R : Type*}
section Semiring
variable [Semiring R]
section
end
section Map
variable {S : Type*} {T : Type*} [Semiring S] [Semiring T]
variable (f : R →+* S) (g : S →+* T)

theorem lhs_map_C (r : R) : map f (C r) = C (f r) := by
  ext
  simp [coeff_C, apply_ite f]

end Map
end Semiring
end PowerSeries
end
