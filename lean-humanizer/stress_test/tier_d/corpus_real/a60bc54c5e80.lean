import Mathlib.CategoryTheory.Adjunction.Unique

open CategoryTheory Functor
variable {C D : Type*} [Category* C] [Category* D]
namespace CategoryTheory.Adjunction
attribute [local simp] homEquiv_unit homEquiv_counit

theorem lhs_homEquiv_symm_rightAdjointUniq_hom_app {F : C ⥤ D} {G G' : D ⥤ C} (adj1 : F ⊣ G)
    (adj2 : F ⊣ G') (x : D) :
    (adj2.homEquiv _ _).symm ((rightAdjointUniq adj1 adj2).hom.app x) = adj1.counit.app x := by
  simp [rightAdjointUniq]

end CategoryTheory.Adjunction
