import Mathlib.GroupTheory.Exponent

universe u
variable {G : Type u}
namespace Monoid
section Monoid
variable (G) [Monoid G]
variable {G}
variable (G)
variable {G}
variable {H : Type*} [Monoid H]
end Monoid
section Submonoid
variable [Monoid G]
end Submonoid
section LeftCancelMonoid
variable [LeftCancelMonoid G] [Finite G]
end LeftCancelMonoid
section CommMonoid
variable [CommMonoid G]
end CommMonoid
section CancelCommMonoid
variable [CancelCommMonoid G]
end CancelCommMonoid
end Monoid
section Group
variable [Group G] {n m : ℤ}
end Group
section PiProd
open Finset Monoid
end PiProd
section ExponentTwo
section Monoid
variable [Monoid G]
end Monoid
section Group
variable [Group G]
end Group
end ExponentTwo

theorem lhs_ringChar_eq_addMonoidExponent (R : Type*) [NonAssocSemiring R] :
    ringChar R = AddMonoid.exponent R := by
  apply dvd_antisymm
  · apply ringChar.dvd
    rw [← nsmul_one, AddMonoid.exponent_nsmul_eq_zero]
  · rw [AddMonoid.exponent_dvd_iff_forall_nsmul_eq_zero]
    intro g
    rw [nsmul_eq_mul, ringChar.Nat.cast_ringChar, zero_mul]

