import Mathlib.CategoryTheory.Comma.Over.Basic

namespace CategoryTheory
universe v₁ v₂ v₃ u₁ u₂ u₃
variable {T : Type u₁} [Category.{v₁} T]
variable {D : Type u₂} [Category.{v₂} D]
namespace Over
variable {X : T}
variable {f g : Over X} (φ : f ⟶ g)

theorem lhs_over_right (U : Over X) : U.right = ⟨⟨⟩⟩ := by simp only

end Over
end CategoryTheory
