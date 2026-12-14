import Mathlib.AlgebraicTopology.SimplicialSet.NonDegenerateSimplicesSubcomplex

universe u
open CategoryTheory
open scoped Simplicial
namespace SSet.Subcomplex
variable {X : SSet.{u}} (A : X.Subcomplex)
namespace N
variable {A}
section
variable (s : A.N) {d : ℕ} (hd : s.dim = d)

theorem lhs_cast_eq_self : s.cast hd = s := by
  subst hd
  rfl

end
end N
end SSet.Subcomplex
