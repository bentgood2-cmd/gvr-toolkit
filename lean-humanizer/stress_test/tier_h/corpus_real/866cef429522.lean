import Mathlib.RingTheory.Extension.ExtendScalars

open KaehlerDifferential
namespace Algebra.Extension
universe w v u
variable {R : Type u} {S : Type v} [CommRing R] [CommRing S] [Algebra R S]

theorem lhs_cotangentExtendScalarsEquiv_symm_toLinearMap (P : Extension.{w} R S) :
    P.cotangentExtendScalarsEquiv.symm.toLinearMap = Cotangent.map P.toExtendScalars := by
  ext x
  obtain ⟨x, rfl⟩ := Cotangent.mk_surjective x
  rfl

end Algebra.Extension
