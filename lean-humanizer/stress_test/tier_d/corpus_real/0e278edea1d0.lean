import Mathlib.Topology.Algebra.Order.Polynomial

open Filter
open scoped Topology
namespace Polynomial
variable {F : Type*} [Field F] [LinearOrder F] [IsStrictOrderedRing F] {P Q : F[X]}
section PolynomialAtTop
end PolynomialAtTop
section PolynomialAtBot

theorem lhs_isBoundedUnder_abs_atBot_iff :
    (IsBoundedUnder (· ≤ ·) atBot (|P.eval ·|)) ↔ P.degree ≤ 0 := by
  rw [← Filter.map_neg_atTop, Filter.isBoundedUnder_map_iff]
  simpa [Function.comp_def] using (P.comp (-X)).isBoundedUnder_abs_atTop_iff

end PolynomialAtBot
end Polynomial
