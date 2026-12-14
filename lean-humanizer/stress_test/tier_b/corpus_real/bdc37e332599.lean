import Mathlib.AlgebraicTopology.SimplicialSet.Nonsingular

universe u
open CategoryTheory Opposite
open scoped MonoidalCategory Simplicial
namespace SSet
variable {X Y : SSet.{u}}

theorem Nonsingular.lhs_δ_injective [X.Nonsingular]
    {n : ℕ} (x : X _⦋n + 1⦌) (hx : x ∈ X.nonDegenerate _)
    (i j : Fin (n + 2)) (hij : X.δ i x = X.δ j x) : i = j := by
  apply SimplexCategory.δ_injective
  apply stdSimplex.objEquiv.symm.injective
  have := mono' x hx
  exact injective_of_mono ((yonedaEquiv.symm x).app _) hij

end SSet
