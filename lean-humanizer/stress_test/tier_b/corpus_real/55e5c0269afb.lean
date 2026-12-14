import Mathlib.CategoryTheory.Limits.Shapes.BinaryBiproducts

noncomputable section
universe w w' v u
open CategoryTheory Opposite
namespace CategoryTheory.Limits
universe uC' uC uD' uD
variable {C : Type uC} [Category.{uC'} C] [HasZeroMorphisms C]
variable {D : Type uD} [Category.{uD'} D] [HasZeroMorphisms D]
namespace BinaryBicones
variable (P Q : C) (F : C ⥤ D) [Functor.PreservesZeroMorphisms F]
end BinaryBicones
namespace BinaryBicone
variable {P P' Q Q' : C}
end BinaryBicone
namespace Bicone
end Bicone
section
variable (C)
end
variable {P Q : C}
section
variable {X Y : C} [HasBinaryBiproduct X Y]
end
section BiprodKernel
section BinaryBicone
variable {X Y : C} (c : BinaryBicone X Y)
variable {c}
end BinaryBicone
section HasBinaryBiproduct
variable (X Y : C) [HasBinaryBiproduct X Y]
section
variable (P Q) [HasBinaryBiproduct P Q]
end
end HasBinaryBiproduct
variable {X Y : C} [HasBinaryBiproduct X Y]
end BiprodKernel
section IsZero
end IsZero
section
variable [HasBinaryBiproducts C]

theorem biprod.lhs_associator_natural {U V W X Y Z : C} (f : U ⟶ X) (g : V ⟶ Y) (h : W ⟶ Z) :
    biprod.map (biprod.map f g) h ≫ (biprod.associator _ _ _).hom
      = (biprod.associator _ _ _).hom ≫ biprod.map f (biprod.map g h) := by
  cat_disch

end
end CategoryTheory.Limits
end
