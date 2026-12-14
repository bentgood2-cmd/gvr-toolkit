import Mathlib.AlgebraicGeometry.OrderOfVanishing.Basic

open WithZero AlgebraicGeometry Order TopologicalSpace CategoryTheory
universe u
variable {X : Scheme.{u}}
namespace AlgebraicGeometry.Scheme
variable [IsIntegral X] [IsLocallyNoetherian X]

theorem lhs_ord_eq_iff {z : X} (hz : coheight z = 1) {f : X.functionField} (hf : f ≠ 0) {n : ℤ} :
    ord f z = n ↔ ordHom z hz f = Multiplicative.ofAdd n := by
  rw [ord_eq_unzero_ordHom hz hf]
  exact WithZero.toAdd_unzero_eq_iff _ _

end AlgebraicGeometry.Scheme
