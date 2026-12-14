import Mathlib.Algebra.Category.ModuleCat.Presheaf.Generator

universe v v₁ u u₁
open CategoryTheory Limits
namespace PresheafOfModules
variable {C : Type u} [Category.{v} C] {R : Cᵒᵖ ⥤ RingCat.{v}}
namespace freeYoneda
variable (R)

theorem lhs_isSeparating : ObjectProperty.IsSeparating (freeYoneda R) := by
  intro M N f₁ f₂ h
  ext ⟨X⟩ m
  obtain ⟨g, rfl⟩ := freeYonedaEquiv.surjective m
  congrm freeYonedaEquiv $(h _ ⟨X⟩ g)

end freeYoneda
end PresheafOfModules
