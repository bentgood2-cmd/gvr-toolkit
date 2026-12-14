import Mathlib.AlgebraicGeometry.Restrict

noncomputable section
open TopologicalSpace CategoryTheory Opposite CategoryTheory.Limits
namespace AlgebraicGeometry
universe v v₁ v₂ u u₁
variable {C : Type u₁} [Category.{v} C]
section
variable {X : Scheme.{u}} (U : X.Opens)
namespace Scheme.Opens
end Scheme.Opens
end
section MorphismRestrict

theorem lhs_pullbackRestrictIsoRestrict_inv_fst {X Y : Scheme.{u}} (f : X ⟶ Y) (U : Y.Opens) :
    (pullbackRestrictIsoRestrict f U).inv ≫ pullback.fst f _ = (f ⁻¹ᵁ U).ι := by
  delta pullbackRestrictIsoRestrict; simp

end MorphismRestrict
end AlgebraicGeometry
end
