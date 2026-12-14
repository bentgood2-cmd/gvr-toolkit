import Mathlib.Algebra.Homology.HomotopyCategory.Plus

open CategoryTheory Limits ZeroObject Pretriangulated HomotopicalAlgebra
variable (C D : Type*) [Category* C] [Category* D] [Preadditive C] [Preadditive D]
  (A : Type*) [Category* A] [Abelian A]
namespace CochainComplex
open HomologicalComplex
variable {C} [HasBinaryBiproducts C]
end CochainComplex
namespace HomotopyCategory
namespace Plus
section
variable [HasZeroObject C] [HasBinaryBiproducts C]
end
end Plus
end HomotopyCategory
namespace CategoryTheory
namespace Functor
variable {C D}
variable (F : C ⥤ D) [F.Additive]

theorem lhs_whiskerRight_quotientCompMapHomotopyCategoryPlusIso_hom_ι :
    whiskerRight F.quotientCompMapHomotopyCategoryPlusIso.hom (HomotopyCategory.Plus.ι D) =
    (associator _ _ _).hom ≫
      whiskerLeft _ F.mapHomotopyCategoryPlusCompι.hom ≫ (associator _ _ _).inv ≫
      whiskerRight (HomotopyCategory.Plus.quotientCompιIso C).hom _ ≫
      (associator _ _ _).hom ≫ whiskerLeft _ (F.mapHomotopyCategoryFactors (.up ℤ)).hom ≫
      (associator _ _ _).inv ≫ whiskerRight F.mapCochainComplexPlusCompι.inv _ ≫
      (associator _ _ _).hom ≫ whiskerLeft _ (HomotopyCategory.Plus.quotientCompιIso D).inv ≫
      (associator _ _ _).inv := by
  ext K
  dsimp
  simp only [quotientCompMapHomotopyCategoryPlusIso_hom_app_hom,
    mapHomotopyCategoryPlusCompι_hom_app, HomotopyCategory.Plus.quotientCompιIso_hom_app,
    mapCochainComplexPlusCompι_inv_app, HomotopyCategory.Plus.quotientCompιIso_inv_app,
    Category.comp_id, Category.id_comp, comp_obj,
    (F.mapHomotopyCategory (.up ℤ)).map_id ((HomotopyCategory.quotient C (.up ℤ)).obj K.obj),
    Functor.mapHomotopyCategoryFactors_hom_app]
  simp [mapHomotopyCategoryPlus, HomotopyCategory.Plus.quotient]
  rfl

end Functor
end CategoryTheory
