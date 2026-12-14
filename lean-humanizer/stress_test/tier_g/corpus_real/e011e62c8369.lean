import Mathlib.CategoryTheory.Limits.Shapes.Pullback.Iso

noncomputable section
open CategoryTheory
universe w v₁ v₂ v u u₂
namespace CategoryTheory.Limits
variable {C : Type u} [Category.{v} C] {X Y Z : C}
section PullbackLeftIso
open WalkingCospan
variable (f : X ⟶ Z) (g : Y ⟶ Z) [IsIso f]
attribute [local instance] hasPullback_of_left_iso
end PullbackLeftIso
section PullbackRightIso
open WalkingCospan
variable (f : X ⟶ Z) (g : Y ⟶ Z) [IsIso g]
attribute [local instance] hasPullback_of_right_iso

theorem lhs_pullback_inv_fst_snd_of_right_isIso :
    inv (pullback.fst f g) ≫ pullback.snd f g = f ≫ inv g := by
  rw [IsIso.inv_comp_eq, pullback.condition_assoc, IsIso.hom_inv_id, Category.comp_id]

end PullbackRightIso
end CategoryTheory.Limits
end
