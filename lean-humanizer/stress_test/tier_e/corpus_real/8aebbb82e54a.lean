import Mathlib.GroupTheory.MonoidLocalization.Maps

set_option doc.verso true
set_option doc.verso.suggestions false
open Function
section CommMonoid
variable {M : Type*} [CommMonoid M] (S : Submonoid M) (N : Type*) [CommMonoid N] {P : Type*}
  [CommMonoid P]
variable {S N}
namespace Submonoid
namespace LocalizationMap
variable (f : LocalizationMap S N)
variable {g : M →* P}
variable (hg : ∀ y : S, IsUnit (g y))
variable {T : Submonoid P} (hy : ∀ y : S, g y ∈ T) {Q : Type*} [CommMonoid Q]
  (k : LocalizationMap T Q)
variable {k}
end LocalizationMap
end Submonoid
namespace Submonoid
namespace LocalizationMap
variable (f : S.LocalizationMap N) {g : M →* P} (hg : ∀ y : S, IsUnit (g y)) {T : Submonoid P}
  {Q : Type*} [CommMonoid Q]
end LocalizationMap
end Submonoid
namespace Localization
variable (f : Submonoid.LocalizationMap S N)
variable {f}

theorem lhs_mulEquivOfQuotient_monoidOf (x) : mulEquivOfQuotient f (monoidOf S x) = f x := by simp

end Localization
end CommMonoid
