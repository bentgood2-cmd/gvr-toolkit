import Mathlib.CategoryTheory.Preadditive.Injective.Basic

set_option doc.verso true
set_option doc.verso.suggestions false
noncomputable section
open CategoryTheory Limits Opposite
universe v v₁ v₂ u₁ u₂
namespace CategoryTheory
variable {C : Type u₁} [Category.{v₁} C]
section
variable (C)
end
namespace Injective
section
open ZeroObject
end
section Adjunction
open CategoryTheory.Functor
variable {D : Type u₂} [Category.{v₂} D]
variable {L : C ⥤ D} {R : D ⥤ C} [PreservesMonomorphisms L]
end Adjunction
section EnoughInjectives
variable [EnoughInjectives C]

theorem lhs_exists_presentation (X : C) : ∃ (p : InjectivePresentation X), IsZero X → IsZero p.J := by
  by_cases h : IsZero X
  · have := h.injective
    exact ⟨{ J := X, f := 𝟙 X}, by tauto⟩
  · exact ⟨(EnoughInjectives.presentation X).some, by tauto⟩

end EnoughInjectives
end Injective
end CategoryTheory
end
