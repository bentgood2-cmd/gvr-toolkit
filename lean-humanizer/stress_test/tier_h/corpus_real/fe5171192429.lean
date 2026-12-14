import Mathlib.CategoryTheory.Limits.Fubini

open CategoryTheory Functor
namespace CategoryTheory.Limits
variable {J K : Type*} [Category* J] [Category* K]
variable {C : Type*} [Category* C]
variable (F : J ⥤ K ⥤ C) (G : J × K ⥤ C)
variable {F}
section
variable (F)
variable [HasLimitsOfShape K C]
section
variable [HasLimit (curry.obj G ⋙ lim)]
end
variable [HasLimit (uncurry.obj F)] [HasLimit (F ⋙ lim)]

theorem lhs_limitUncurryIsoLimitCompLim_inv_π {j} {k} :
    (limitUncurryIsoLimitCompLim F).inv ≫ limit.π _ (j, k) =
      (limit.π _ j ≫ limit.π _ k) := by
  rw [← cancel_epi (limitUncurryIsoLimitCompLim F).hom]
  simp

end
end CategoryTheory.Limits
