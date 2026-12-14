import Mathlib.AlgebraicTopology.SimplexCategory.Defs

universe v
open CategoryTheory
namespace SimplexCategory
open Simplicial
namespace Hom
end Hom
namespace Truncated

theorem Hom.lhs_tr_id {n : ℕ} (a : SimplexCategory) (ha : a.len ≤ n := by trunc) :
    Hom.tr (𝟙 a) ha = 𝟙 _ := rfl

end Truncated
end SimplexCategory
