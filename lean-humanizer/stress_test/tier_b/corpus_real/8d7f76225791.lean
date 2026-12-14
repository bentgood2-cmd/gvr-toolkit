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

theorem lhs_bot_mul : ⊥ * I = ⊥ := by simp

end Semiring
end Ideal
