import Mathlib.Algebra.GroupWithZero.Associated

set_option doc.verso true
set_option doc.verso.suggestions false
variable {M N P : Type*}
local infixl:50 " ~ᵤ " => Associated
namespace Associated
end Associated
attribute [local instance] Associated.setoid

theorem lhs_associated_unit_mul_left {N : Type*} [CommMonoid N] (a u : N) (hu : IsUnit u) :
    Associated (u * a) a := by
  rw [mul_comm]
  exact associated_mul_unit_left _ _ hu

