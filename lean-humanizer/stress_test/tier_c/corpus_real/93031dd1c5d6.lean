import Mathlib.GroupTheory.MonoidLocalization.Basic

open Function
namespace AddSubmonoid
variable {M : Type*} [AddCommMonoid M] (S : AddSubmonoid M) (N : Type*) [AddCommMonoid N]
end AddSubmonoid
section CommMonoid
variable {M : Type*} [CommMonoid M] (S : Submonoid M) (N : Type*) [CommMonoid N] {P : Type*}
  [CommMonoid P]
namespace Submonoid
end Submonoid
namespace Localization
variable {S}
end Localization
namespace Localization
variable {S}
universe u
section Scalar
variable {R : Type*}
end Scalar
end Localization
variable {S N}
namespace MonoidHom
end MonoidHom
namespace Submonoid
namespace IsLocalizationMap

theorem lhs_map_one {F : Type*} [FunLike F M N] [MulHomClass F M N]
    {f : F} (hf : IsLocalizationMap S f) : f 1 = 1 := by
  rw [← (hf.map_units 1).mul_right_inj, mul_one]
  exact (map_mul ..).symm.trans congr(f $(mul_one _))

end IsLocalizationMap
end Submonoid
end CommMonoid
