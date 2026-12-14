import Mathlib.CategoryTheory.Limits.Presheaf

namespace CategoryTheory
open Category Limits Opposite ConcreteCategory
universe w v₁ v₂ v₃ u₁ u₂ u₃
variable {C : Type u₁} [Category.{v₁} C]
namespace Presheaf
variable {ℰ : Type u₂} [Category.{v₂} ℰ] (A : C ⥤ ℰ)
section
variable {A} (P : ℰᵒᵖ ⥤ Type max w v₁ v₂)
  [(uliftYoneda.{max w v₂}).HasPointwiseLeftKanExtension A]
  (L : (Cᵒᵖ ⥤ Type max w v₁ v₂) ⥤ ℰ)
  (α : A ⟶ uliftYoneda.{max w v₂} ⋙ L) [L.IsLeftKanExtension α]
variable (A)
end
variable {A : C ⥤ ℰ}
variable [uliftYoneda.{max w v₂}.HasPointwiseLeftKanExtension A]
section
variable {D : Type u₂} [Category.{v₂} D] (F : C ⥤ D)
namespace compULiftYonedaIsoULiftYonedaCompLan
variable {F}
section
variable {X : C} {G : (Cᵒᵖ ⥤ Type max w v₁ v₂) ⥤ Dᵒᵖ ⥤ Type max w v₁ v₂}
  (φ : F ⋙ uliftYoneda.{max w v₁} ⟶ uliftYoneda.{max w v₂} ⋙ G)

theorem lhs_uliftYonedaEquiv_ι_presheafHom (P : Cᵒᵖ ⥤ Type max w v₁ v₂) {X : C}
    (f : uliftYoneda.{max w v₂}.obj X ⟶ P) :
    uliftYonedaEquiv (f ≫ presheafHom.{w} φ P) =
      (G.map f).app (Opposite.op (F.obj X)) ((φ.app X).app _ (ULift.up (𝟙 _))) := by
  obtain ⟨x, rfl⟩ := uliftYonedaEquiv.symm.surjective f
  erw [(colimitOfRepresentable P).fac _ (Opposite.op (P.elementsMk _ x))]
  dsimp only [coconeApp]
  apply Equiv.apply_symm_apply

end
end compULiftYonedaIsoULiftYonedaCompLan
end
end Presheaf
end CategoryTheory
