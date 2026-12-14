import Mathlib.LinearAlgebra.Span.Basic

variable {R R₂ K M M₂ V S : Type*}
namespace Submodule
open Function Set
open scoped Pointwise
section AddCommMonoid
variable [Semiring R] [AddCommMonoid M] [Module R M]
variable {x : M} (p p' : Submodule R M)
variable [Semiring R₂] {σ₁₂ : R →+* R₂}
variable [AddCommMonoid M₂] [Module R₂ M₂]
variable {s t : Set M}
section
variable {N : Type*} [AddCommMonoid N] [Module R N]
end
section IsScalarTower
variable (S)
variable [Semiring S] [SMul R S] [Module S M] [IsScalarTower R S M] (p : Submodule R M)
variable (R s)
end IsScalarTower
section DistribMulAction
variable {α : Type*} [Monoid α] [DistribMulAction α M] [SMulCommClass α R M]
end DistribMulAction
variable {M' : Type*} [AddCommMonoid M'] [Module R M'] (q₁ q₁' : Submodule R M')
end AddCommMonoid
section AddCommGroup
variable {R M : Type*} [Semiring R] [AddCommGroup M] [Module R M]
variable {R M : Type*} [Ring R] [AddCommGroup M] [Module R M]
end AddCommGroup
section AddCommGroup
variable [Semiring R] [Semiring R₂]
variable [AddCommGroup M] [Module R M] [AddCommGroup M₂] [Module R₂ M₂]
variable {τ₁₂ : R →+* R₂} [RingHomSurjective τ₁₂]
end AddCommGroup
section Ring
variable [Ring R] [Semiring R₂]
variable [AddCommGroup M] [Module R M] [AddCommGroup M₂] [Module R₂ M₂]
variable {τ₁₂ : R →+* R₂} [RingHomSurjective τ₁₂]
variable {p p' : Submodule R M}
end Ring
section DivisionRing
variable [DivisionRing K] [AddCommGroup V] [Module K V] {s : Submodule K V} {x : V}
end DivisionRing
end Submodule
namespace LinearMap
open Submodule Function
section AddCommGroup
variable [Semiring R] [Semiring R₂]
variable [AddCommGroup M] [AddCommGroup M₂]
variable [Module R M] [Module R₂ M₂]
variable {τ₁₂ : R →+* R₂} [RingHomSurjective τ₁₂]
end AddCommGroup
section
variable (R) (M) [Semiring R] [AddCommMonoid M] [Module R M]
variable {R M}

theorem lhs_isIdempotentElem_map_one_iff {f : Module.End R R} :
    IsIdempotentElem (f 1) ↔ IsIdempotentElem f := by
  rw [IsIdempotentElem, ← smul_eq_mul, ← map_smul, smul_eq_mul, mul_one, IsIdempotentElem,
    LinearMap.ext_iff]
  simp_rw [mul_apply_eq_comp]
  exact ⟨fun h r ↦ by rw [← mul_one r, ← smul_eq_mul, map_smul, map_smul, h], (· 1)⟩

end
end LinearMap
