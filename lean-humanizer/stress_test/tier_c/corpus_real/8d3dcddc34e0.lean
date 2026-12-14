import Mathlib.CategoryTheory.Sites.MayerVietorisSquare

universe v v' u u'
namespace CategoryTheory
open Limits Opposite
variable {C : Type u} [Category.{v} C] {J : GrothendieckTopology C}
namespace GrothendieckTopology
variable (J)
namespace MayerVietorisSquare
variable {J}
section
variable [HasWeakSheafify J (Type v)]
variable (S : J.MayerVietorisSquare)

theorem lhs_sheafCondition_iff_bijective_toPullbackObj (P : Cᵒᵖ ⥤ Type v') :
    S.SheafCondition P ↔ Function.Bijective (S.toPullbackObj P) := by
  have := (S.toSquare.op.map P).pullbackCone.isLimitEquivBijective
  exact ⟨fun h ↦ this h.isLimit, fun h ↦ Square.IsPullback.mk _ (this.symm h)⟩

end
end MayerVietorisSquare
end GrothendieckTopology
end CategoryTheory
