import Mathlib.CategoryTheory.Limits.Preserves.Shapes.Equalizers

noncomputable section
universe w v₁ v₂ u₁ u₂
open CategoryTheory CategoryTheory.Category CategoryTheory.Limits
variable {C : Type u₁} [Category.{v₁} C]
variable {D : Type u₂} [Category.{v₂} D]
variable (G : C ⥤ D)
namespace CategoryTheory.Limits
section Equalizers
variable {X Y Z : C} {f g : X ⟶ Y} {h : Z ⟶ X} (w : h ≫ f = h ≫ g)
variable (f g)
variable [HasEqualizer f g]
variable [HasEqualizer (G.map f) (G.map g)]
variable [PreservesLimit (parallelPair f g) G]

theorem PreservesEqualizer.lhs_iso_inv_ι :
    (PreservesEqualizer.iso G f g).inv ≫ G.map (equalizer.ι f g) =
      equalizer.ι (G.map f) (G.map g) := by
  rw [← Iso.cancel_iso_hom_left (PreservesEqualizer.iso G f g), ← Category.assoc, Iso.hom_inv_id]
  simp

end Equalizers
end CategoryTheory.Limits
end
