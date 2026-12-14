import Mathlib.GroupTheory.OreLocalization.Basic

universe u
open OreLocalization
namespace OreLocalization
variable {R : Type*} [Monoid R] (S : Submonoid R) [OreSet S] (X) [MulAction R X]
end OreLocalization
namespace OreLocalization
section Monoid
variable (R : Type*) [Monoid R] (S : Submonoid R) [OreSet S]
attribute [local instance] oreEqv
variable {R S}
variable {X} [MulAction R X]

theorem lhs_mul_inv (s s' : S) : ((s : R) /ₒ s') * ((s' : R) /ₒ s) = 1 := by
  simp [oreDiv_mul_char (s : R) s' s' s 1 1 (by simp)]

end Monoid
end OreLocalization
