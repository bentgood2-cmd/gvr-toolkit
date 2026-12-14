import Mathlib.Algebra.Squarefree.Basic

variable {R : Type*}
section SquarefreeGcdOfSquarefree
variable {α : Type*} [CommMonoidWithZero α] [GCDMonoid α]
end SquarefreeGcdOfSquarefree
section Irreducible
variable [CommMonoidWithZero R] [WfDvdMonoid R]
end Irreducible
section IsRadical
section
variable [CommMonoidWithZero R] [DecompositionMonoid R]
end
variable [CommMonoidWithZero R] [IsCancelMulZero R] {x y p d : R}
namespace Squarefree

theorem lhs_pow_dvd_of_squarefree_of_pow_succ_dvd_mul_right {k : ℕ}
    (hx : Squarefree x) (hp : Prime p) (h : p ^ (k + 1) ∣ x * y) :
    p ^ k ∣ y := by
  by_cases hxp : p ∣ x
  · obtain ⟨x', rfl⟩ := hxp
    have hx' : ¬ p ∣ x' := fun contra ↦ hp.not_isUnit <| hx p (mul_dvd_mul_left p contra)
    replace h : p ^ k ∣ x' * y := by
      rw [pow_succ', mul_assoc] at h
      exact (mul_dvd_mul_iff_left hp.ne_zero).mp h
    exact hp.pow_dvd_of_dvd_mul_left _ hx' h
  · exact (pow_dvd_pow _ k.le_succ).trans (hp.pow_dvd_of_dvd_mul_left _ hxp h)

end Squarefree
end IsRadical
