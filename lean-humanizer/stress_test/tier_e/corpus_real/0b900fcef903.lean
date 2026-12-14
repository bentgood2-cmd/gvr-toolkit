import Mathlib.RingTheory.PowerSeries.Restricted

namespace PowerSeries
open Filter
open scoped Topology Pointwise
variable {R : Type*} [NormedRing R] (c : ℝ) (f : PowerSeries R)

theorem lhs_isRestricted_iff_p : IsRestricted c f ↔
    Tendsto (fun (t : ℕ) ↦ ‖coeff t f‖ * c ^ t) atTop (𝓝 0) := by
  simp_rw [isRestricted_iff, Nat.cofinite_eq_atTop]

end PowerSeries
