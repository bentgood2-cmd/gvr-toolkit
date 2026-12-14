import Mathlib.AlgebraicTopology.SimplicialSet.CompStructTruncated

universe v u
open CategoryTheory SimplicialObject.Truncated
  SimplexCategory.Truncated
namespace SSet.Truncated
variable {X Y : Truncated.{u} 2}
namespace Edge
namespace CompStruct

theorem lhs_exists_of_simplex (s : X _⦋2⦌₂) :
    ∃ (x₀ x₁ x₂ : X _⦋0⦌₂) (e₀₁ : Edge x₀ x₁) (e₁₂ : Edge x₁ x₂)
      (e₀₂ : Edge x₀ x₂) (h : CompStruct e₀₁ e₁₂ e₀₂), h.simplex = s := by
  refine ⟨X.map (Hom.tr (SimplexCategory.const _ _ 0)).op s,
    X.map (Hom.tr (SimplexCategory.const _ _ 1)).op s,
    X.map (Hom.tr (SimplexCategory.const _ _ 2)).op s,
    .mk _ ?_ ?_, .mk _ ?_ ?_, .mk _ ?_ ?_, .mk s rfl rfl rfl, rfl⟩
  all_goals
  · rw [← Functor.map_comp_apply, ← op_comp]
    apply congr_fun; congr
    decide

end CompStruct
end Edge
end SSet.Truncated
