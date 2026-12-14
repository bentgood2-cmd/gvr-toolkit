import Mathlib.AlgebraicTopology.SimplicialSet.Degenerate

universe u
open CategoryTheory Limits Opposite
open scoped Simplicial
namespace SSet
variable (X : SSet.{u})
variable {n : ℕ}

theorem lhs_mem_degenerate_iff_notMem_nonDegenerate (x : X _⦋n⦌) :
    x ∈ X.degenerate n ↔ x ∉ X.nonDegenerate n := by
  simp [nonDegenerate]

end SSet
