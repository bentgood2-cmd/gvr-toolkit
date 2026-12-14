import Mathlib.RingTheory.PowerSeries.Expand

namespace PowerSeries
variable {τ R S : Type*} [CommRing R] [CommRing S] (p : ℕ) (hp : p ≠ 0)

theorem lhs_expand_apply (f : PowerSeries R) : expand p hp f = subst (X ^ p) f := by
  simp [expand, MvPowerSeries.expand, subst, X]

end PowerSeries
