import Mathlib.RingTheory.Ideal.Operations

universe u v w x
open Module
open scoped Pointwise
namespace Submodule
variable {R : Type u} {M : Type v} {M' F G : Type*}
section Semiring
variable [Semiring R] [AddCommMonoid M] [Module R M]
variable {I J : Ideal R} {N : Submodule R M}
variable (I J N)
variable {M' : Type w} [AddCommMonoid M'] [Module R M']
variable {I}
variable (S : Set R) (T : Set M)
variable [I.IsTwoSided]
variable (I)
end Semiring
section CommSemiring
variable [CommSemiring R] [AddCommMonoid M] [Module R M] [AddCommMonoid M'] [Module R M']
open scoped Pointwise
variable {I : Ideal R} {N : Submodule R M}
variable (S : Set R) (T : Set M)
end CommSemiring
end Submodule
namespace Ideal
section Add
variable {R : Type u} [Semiring R]
end Add
section Semiring
variable {R : Type u} [Semiring R] {I J K L : Ideal R}
variable (I)
variable {I}
variable (I J K)
variable {I J K}

theorem lhs_pow_le_pow_right {m n : ℕ} (h : m ≤ n) : I ^ n ≤ I ^ m := by
  obtain _ | m := m
  · rw [Submodule.pow_zero, one_eq_top]; exact le_top
  obtain ⟨n, rfl⟩ := Nat.exists_eq_add_of_le h
  rw [add_comm, Submodule.pow_add _ m.add_one_ne_zero]
  exact mul_le_right

end Semiring
end Ideal
