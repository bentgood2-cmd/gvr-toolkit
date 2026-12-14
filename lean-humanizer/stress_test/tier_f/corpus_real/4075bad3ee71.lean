import Mathlib.AlgebraicGeometry.Morphisms.AffineAnd

universe v u
open CategoryTheory TopologicalSpace Opposite MorphismProperty
namespace AlgebraicGeometry
section
variable (Q : ∀ {R S : Type u} [CommRing R] [CommRing S], (R →+* S) → Prop)
attribute [local simp] AffineTargetMorphismProperty.toProperty_apply
variable {Q}

theorem lhs_targetAffineLocally_affineAnd_iff_p (hQi : RingHom.RespectsIso Q)
    {X Y : Scheme.{u}} (f : X ⟶ Y) :
    targetAffineLocally (affineAnd Q) f ↔
      IsAffineHom f ∧ ∀ U : Y.Opens, IsAffineOpen U → Q (f.app U).hom := by
  rw [targetAffineLocally_affineAnd_iff hQi, isAffineHom_iff]
  aesop

end
end AlgebraicGeometry
