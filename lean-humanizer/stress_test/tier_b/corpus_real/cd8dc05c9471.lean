import Mathlib.RingTheory.OrderOfVanishing.Basic

open LinearMap Pointwise IsLocalization Ideal WithZero
variable {R : Type*} {M : Type*} [AddCommMonoid M]
namespace Ring
variable (R) [Ring R]
end Ring
variable [CommRing R] [Module R M]
namespace Ring
variable (R)
variable {R}
section IsPrincipalIdealRing
variable [IsPrincipalIdealRing R]
end IsPrincipalIdealRing
variable (R)

theorem lhs_ordMonoidWithZeroHom_eq_zero_iff [Nontrivial R] (y : nonZeroDivisors R) :
    ordMonoidWithZeroHom R y = 0 ↔ ord R y = ⊤ := by
  simp only [ordMonoidWithZeroHom, MonoidWithZeroHom.coe_mk, ZeroHom.coe_mk, SetLike.coe_mem,
    ↓reduceIte]
  generalize ord R y = k
  cases k
  all_goals simp

end Ring
