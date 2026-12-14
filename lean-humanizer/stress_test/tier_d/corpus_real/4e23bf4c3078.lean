import Mathlib.RingTheory.FractionalIdeal.Extended

open IsLocalization FractionalIdeal Module Submodule
namespace FractionalIdeal
section RingHom
variable {A : Type*} [CommRing A] {B : Type*} [CommRing B] {f : A →+* B}
variable {K : Type*} {M : Submonoid A} [CommRing K] [Algebra A K] [IsLocalization M K]
variable (L : Type*) {N : Submonoid B} [CommRing L] [Algebra B L] [IsLocalization N L]
variable (hf : M ≤ Submonoid.comap f N)
variable (I : FractionalIdeal M K) (J : FractionalIdeal M K)
local notation "map_f" => (IsLocalization.map (S := K) L f hf)
variable {I}
variable (I)
end RingHom
section Algebra
open scoped nonZeroDivisors
variable {A K : Type*} (L B : Type*) [CommRing A] [IsDomain A] [CommRing B] [IsDomain B]
  [Algebra A B] [IsTorsionFree A B] [Field K] [Field L] [Algebra A K] [Algebra B L]
  [IsFractionRing A K] [IsFractionRing B L] {I : FractionalIdeal A⁰ K}
variable [Algebra K L] [Algebra A L] [IsScalarTower A B L] [IsScalarTower A K L]
  [Algebra.IsIntegral A B]
section IsDedekindDomain
set_option linter.overlappingInstances false
variable [IsDedekindDomain A] [IsDedekindDomain B]

theorem lhs_extendedHom_eq_one_iff : extendedHom L B I = 1 ↔ I = 1 := by
  rw [le_antisymm_iff, extendedHom_le_one_iff, one_le_extendedHom_iff, ← le_antisymm_iff]

end IsDedekindDomain
end Algebra
end FractionalIdeal
