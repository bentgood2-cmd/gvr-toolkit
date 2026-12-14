import Mathlib.NumberTheory.EllipticDivisibilitySequence

open scoped nonZeroDivisors
variable {R S : Type*} [CommRing R] [CommRing S] (W : ℤ → R) {F : Type*} [FunLike F R S]
  [RingHomClass F R S] (f : F)
namespace IsEllipticNet

theorem lhs_atomRel_abs₁ (neg : W.Odd) (a b c d : ℤ) : atomRel W |a| b c d = atomRel W a b c d := by
  simp_rw [atomRel, atom_abs_left neg]

end IsEllipticNet
