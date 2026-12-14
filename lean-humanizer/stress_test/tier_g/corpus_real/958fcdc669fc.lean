import Mathlib.CategoryTheory.Functor.KanExtension.DenseAtCoyoneda

universe w v u
namespace CategoryTheory
open Opposite Limits
variable {C : Type u} [Category.{v} C]
namespace Functor.Elements
variable [LocallySmall.{w} C] (P : C ⥤ Type w)
variable [HasColimitsOfShape P.Elementsᵒᵖ (Type w)]

theorem lhs_shrinkYonedaCompWhiskeringLeftObjπCompColimIso_inv_app_apply (u : P.Elements) :
      (shrinkYonedaCompWhiskeringLeftObjπCompColimIso P).inv.app _ u.val =
      (colimit.ι ((π P).op ⋙ shrinkYoneda.{w}.obj u.obj) (op u)
        (shrinkYonedaObjObjEquiv.symm (𝟙 _))) := by
  have := congr($((colim.isColimitCoconeCompFlip _ _).comp_coconePointUniqueUpToIso_inv
    (isColimitShrinkCoyonedaCocone P) (op u)).app u.obj (shrinkYonedaObjObjEquiv.symm (𝟙 _)))
  simp [shrinkYonedaCompWhiskeringLeftObjπCompColimIso, ← dsimp% this,
    shrinkCoyonedaEquiv_symm_app_shrinkCoyonedaObjObjEquiv_symm.{w}]

end Functor.Elements
end CategoryTheory
