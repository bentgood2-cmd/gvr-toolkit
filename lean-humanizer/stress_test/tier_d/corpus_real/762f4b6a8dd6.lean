import Mathlib.Algebra.Group.DivInvMonoid

open Function
variable {G : Type*}
section InvolutiveInv
variable [InvolutiveInv G]
end InvolutiveInv
section DivInvMonoid
variable [DivInvMonoid G]

theorem lhs_zpow_two (a : G) : a ^ (2 : ℤ) = a * a := by rw [zpow_ofNat, pow_two]

end DivInvMonoid
