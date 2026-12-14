import Mathlib.CategoryTheory.Bicategory.Span.Basic

namespace CategoryTheory
variable {C : Type*} [Category* C]
  (Wₗ : MorphismProperty C)
  (Wᵣ : MorphismProperty C)
namespace Span
variable {Wₗ Wᵣ} {c c' : C}
variable [Wₗ.ContainsIdentities] [Wᵣ.ContainsIdentities] [Wₗ.HasPullbacksAgainst Wᵣ]
    [Wₗ.IsStableUnderBaseChangeAgainst Wᵣ] [Wᵣ.IsStableUnderBaseChangeAgainst Wₗ]
    [Wₗ.IsStableUnderComposition] [Wᵣ.IsStableUnderComposition]
namespace SpanBicat
section compAPI
variable {X Y Z : SpanBicat C Wₗ Wᵣ} (S₁ : X ⟶ Y) (S₂ : Y ⟶ Z)
variable {S₁ S₂}
section
variable (S : X ⟶ Z) (fₗ : S.apex ⟶ S₁.apex) (fᵣ : S.apex ⟶ S₂.apex)
end
end compAPI
open CategoryTheory.Bicategory
section
variable {W X Y Z : SpanBicat C Wₗ Wᵣ}

theorem lhs_leftUnitor_inv_hom_πₗ (S : X ⟶ Y) :
    (λ_ S).inv.hom ≫ πₗ .. = S.l := by simp [Bicategory.leftUnitor, leftUnitor]

end
end SpanBicat
end Span
end CategoryTheory
