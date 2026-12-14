import Mathlib.CategoryTheory.Limits.FunctorCategory.Shapes.Products

universe w v v₁ v₂ u u₁ u₂
namespace CategoryTheory.Limits
variable {C : Type u} [Category.{v} C] {D : Type u₁} [Category.{v₁} D]
  {α : Type w}
section Product
variable [HasLimitsOfShape (Discrete α) C]

theorem lhs_piObjIso_hom_comp_π (f : α → D ⥤ C) (d : D) (s : α) :
    (piObjIso f d).hom ≫ Pi.π (fun s => (f s).obj d) s = (Pi.π f s).app d := by
  simp [piObjIso]

end Product
end CategoryTheory.Limits
