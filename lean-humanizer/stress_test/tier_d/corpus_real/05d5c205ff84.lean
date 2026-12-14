import Mathlib.CategoryTheory.Monoidal.Action.Basic

namespace CategoryTheory.MonoidalCategory
variable (C D : Type*)
variable [Category* C] [Category* D]
namespace MonoidalLeftAction
end MonoidalLeftAction
namespace MonoidalLeftAction
open Category
variable {C D} [MonoidalCategory C] [MonoidalLeftAction C D]
section
variable (C D)
end
end MonoidalLeftAction
namespace MonoidalRightAction
end MonoidalRightAction
namespace MonoidalRightAction
open Category
variable {C D} [MonoidalCategory C] [MonoidalRightAction C D]

theorem lhs_id_actionHom (d : D) {c c' : C} (f : c ⟶ c') :
    (𝟙 d) ⊙ᵣₘ f = d ⊴ᵣ f := by
  simp [actionHom_def]

end MonoidalRightAction
end CategoryTheory.MonoidalCategory
