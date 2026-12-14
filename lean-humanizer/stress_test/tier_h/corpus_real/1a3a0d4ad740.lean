import Mathlib.RingTheory.Coprime.Basic

universe u v
section CommSemiring
variable {R : Type u} [CommSemiring R] (x y z w : R)
variable {x y z w}

theorem IsCoprime.lhs_of_add_mul_left_right (h : IsCoprime x (y + x * z)) : IsCoprime x y := by
  rw [isCoprime_comm] at h ⊢
  exact h.of_add_mul_left_left

end CommSemiring
