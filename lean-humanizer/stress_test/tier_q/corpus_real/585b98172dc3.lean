import Mathlib.CategoryTheory.MorphismProperty.OfObjectProperty

namespace CategoryTheory.MorphismProperty
variable {C : Type*} [Category* C]
variable (P Q : ObjectProperty C)

theorem lhs_ofObjectProperty_inverseImage {D : Type*} [Category* D] (F : D ⥤ C) :
    ofObjectProperty (P.inverseImage F) (Q.inverseImage F) =
    (ofObjectProperty P Q).inverseImage F := by
  rfl

end CategoryTheory.MorphismProperty
