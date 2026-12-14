import Mathlib.Topology.LocallyFinsupp

open Filter Function Set
open scoped Topology
variable
  {X : Type*} [TopologicalSpace X] {U : Set X}
  {Y : Type*}
namespace Function.locallyFinsuppWithin
section Lattice
variable [Lattice Y]
variable [AddCommGroup Y]
end Lattice
section LinearOrder
variable [AddCommGroup Y] [LinearOrder Y] [IsOrderedAddMonoid Y]

theorem lhs_nsmul_posPart (n : ℕ) (f : locallyFinsuppWithin U Y) : (n • f)⁺ = n • f⁺ := by
  ext x
  simp only [posPart, max_apply, coe_nsmul, Pi.smul_apply, coe_zero, Pi.zero_apply]
  by_cases h : f x < 0
  · simpa [max_eq_right_of_lt h] using nsmul_le_nsmul_right h.le n
  · simpa [not_lt.1 h] using nsmul_nonneg (not_lt.1 h) n

end LinearOrder
end Function.locallyFinsuppWithin
