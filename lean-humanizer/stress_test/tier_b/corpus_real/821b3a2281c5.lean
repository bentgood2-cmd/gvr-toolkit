import Mathlib.AlgebraicTopology.SimplexCategory.Basic

universe u
open CategoryTheory Limits
open scoped Simplicial
namespace SimplexCategory
section Init

theorem lhs_mkOfSucc_eq_id : mkOfSucc (0 : Fin 1) = 𝟙 _ := by decide

end Init
end SimplexCategory
