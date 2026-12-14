import Mathlib.AlgebraicTopology.SimplicialSet.Skeleton

universe u
open CategoryTheory Limits Opposite HomotopicalAlgebra
open scoped Simplicial
namespace SSet
variable (X : SSet.{u})

theorem lhs_mem_skeleton {i : ℕ} (x : X _⦋i⦌) {n : ℕ} (hi : i < n := by lia) :
    x ∈ (X.skeleton n).obj _ := by
  obtain ⟨j, f, _, y, rfl⟩ := X.exists_nonDegenerate x
  suffices Subcomplex.ofSimplex y.1 ≤ X.skeleton n from
    (X.skeleton n).map _ (this _ (Subcomplex.mem_ofSimplex_obj _))
  exact le_trans (by exact le_trans (by rfl) (le_iSup _ y))
    (le_iSup _ ⟨j, lt_of_le_of_lt
      (SimplexCategory.len_le_of_epi f) hi⟩)

end SSet
