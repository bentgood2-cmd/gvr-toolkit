import Mathlib.AlgebraicTopology.SimplicialSet.Dimension

universe u
open CategoryTheory Opposite
open scoped Simplicial
namespace SSet
section
variable (X : SSet.{u}) (d : ℕ) [X.HasDimensionLT d] (n : ℕ)

theorem lhs_nonDegenerate_eq_empty_of_hasDimensionLT (hn : d ≤ n := by lia) : X.nonDegenerate n = ∅ := by
  simp [nonDegenerate, X.degenerate_eq_univ_of_hasDimensionLT d n hn]

end
end SSet
