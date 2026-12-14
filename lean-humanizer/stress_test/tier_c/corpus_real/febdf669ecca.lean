import Mathlib.CategoryTheory.MorphismProperty.Limits

universe w w' v u
namespace CategoryTheory
open Category Limits
namespace MorphismProperty
variable {C : Type u} [Category.{v} C]
section
variable (P : MorphismProperty C)
variable (C)
variable {C P}
end
section LimitsOfShape
variable (W : MorphismProperty C) (J : Type*) [Category* J]
variable {W J}
end LimitsOfShape
section ColimitsOfShape
variable (W : MorphismProperty C) (J : Type*) [Category* J]
variable {W J}
end ColimitsOfShape
section Coproducts
variable (W : MorphismProperty C)
end Coproducts
section Products
variable (W : MorphismProperty C)
end Products
section Diagonal
variable [HasPullbacks C] {P : MorphismProperty C}

theorem lhs_hasOfPostcompProperty_iff_le_diagonal [P.IsStableUnderBaseChange]
    [P.IsMultiplicative] {Q : MorphismProperty C} [Q.IsStableUnderBaseChange] :
    P.HasOfPostcompProperty Q ↔ Q ≤ P.diagonal := by
  refine ⟨fun hP X Y f hf ↦ ?_, fun hP ↦ ⟨fun {Y X S} g f hf hcomp ↦ ?_⟩⟩
  · exact hP.of_postcomp _ _ (Q.pullback_fst _ _ hf) (by simpa using P.id_mem X)
  · set gr : Y ⟶ pullback (g ≫ f) f := pullback.lift (𝟙 Y) g (by simp)
    have : g = gr ≫ pullback.snd _ _ := by simp [gr]
    rw [this]
    apply P.comp_mem
    · exact P.of_isPullback (pullback_lift_diagonal_isPullback g f) (hP _ hf)
    · exact P.pullback_snd _ _ hcomp

end Diagonal
end MorphismProperty
end CategoryTheory
