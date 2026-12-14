import Mathlib.NumberTheory.RamificationInertia.HilbertTheory

namespace Ideal
variable {B : Type*} [CommRing B] (G : Type*) [Group G] [MulSemiringAction G B]
  (P : Ideal B) (R : Type*) [CommRing R] [Algebra R B]
open MulAction Pointwise
section basic
variable (L : Type*) [Field L] [Algebra B L] [IsFractionRing B L]
  [MulSemiringAction G L] [SMulDistribClass G B L]
end basic
section rank
variable [IsDomain B] {A : Type*} [CommRing A] [IsDomain A] [Algebra A B] [Module.Finite A B]
  [Module.Flat A B] [FaithfulSMul R B] [IsGaloisGroup G A B] (p : Ideal A) [p.IsPrime]
  [P.IsPrime] [P.LiesOver p] [Algebra.HasSeparableResidueFieldsAt A B p]
variable [Algebra A R] [IsScalarTower A R B]
end rank
end Ideal
variable (A K L : Type*) {B : Type*} [Field K] [Field L] [Algebra K L] [CommRing A] [CommRing B]
  [Algebra A B] (p : Ideal A) (P : Ideal B) [P.LiesOver p]
open MulAction Pointwise Ideal
section basic
variable (D : Type*) [Field D] [Algebra D L]
variable (E : Type*) [Field E] [Algebra E L]
variable [MulSemiringAction Gal(L/K) B]
variable (G : Type*) [Group G] [Finite G] [MulSemiringAction G L] [IsGaloisGroup G K L]
  [MulSemiringAction G B]
section of_isGaloisGroup
variable [Algebra B L] [IsFractionRing B L] [SMulDistribClass Gal(L/K) B L] [SMulDistribClass G B L]
end of_isGaloisGroup
variable (D' : Type*) [Field D'] [Algebra D' L] (E' : Type*) [Field E'] [Algebra E' L]

theorem IsInertiaField.lhs_algebraMap_ringEquiv_apply [IsInertiaField K L P E]
    [IsInertiaField K L P E'] (x : E) :
    algebraMap E' L (IsInertiaField.ringEquiv K L P E E' x) = algebraMap E L x := by
  simp [IsInertiaField.ringEquiv, IsGaloisGroup.ringEquiv]

end basic
