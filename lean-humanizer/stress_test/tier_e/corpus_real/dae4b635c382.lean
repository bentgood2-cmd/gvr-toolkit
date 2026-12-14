import Mathlib.AlgebraicGeometry.Limits

universe u v
open CategoryTheory CategoryTheory.Limits Opposite TopologicalSpace
attribute [local instance] Opposite.small
namespace AlgebraicGeometry
section Initial
end Initial
section Coproduct
variable {ι : Type u} (f : ι → Scheme.{u})
variable {σ : Type v} (g : σ → Scheme.{u})
variable (X Y : Scheme.{u})
variable {X Y}
variable (R S : Type u) [CommRing R] [CommRing S]
end Coproduct
section IsAffine

theorem Scheme.lhs_isAffine_of_isLimit {I : Type*} [Category* I] {D : I ⥤ Scheme.{u}}
    (c : Cone D) (hc : IsLimit c) [∀ i, IsAffine (D.obj i)] :
    IsAffine c.pt := by
  let α : D ⟶ (D ⋙ Scheme.Γ.rightOp) ⋙ Scheme.Spec := D.whiskerLeft ΓSpec.adjunction.unit
  have (i : _) : IsIso (α.app i) := IsAffine.affine
  have : IsIso α := NatIso.isIso_of_isIso_app α
  have : c.pt ≅ Spec Γ(c.pt, ⊤) := hc.conePointUniqueUpToIso ((IsLimit.postcomposeHomEquiv
    (asIso α).symm _).symm (isLimitOfPreserves (Scheme.Γ.rightOp ⋙ Scheme.Spec) hc))
  exact .of_isIso this.hom

end IsAffine
end AlgebraicGeometry
