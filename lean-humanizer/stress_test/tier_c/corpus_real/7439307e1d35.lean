import Mathlib.RingTheory.Finiteness.Finsupp

open Function (Surjective)
open Finsupp
namespace LinearMap
variable {R M N ι : Type*} (S : Type*) [Semiring R] [AddCommMonoid M] [AddCommMonoid N]
variable [Module R M] [Module R N] [Semiring S] [Module S N] [SMulCommClass R S N]
variable (R M N ι)

theorem lhs_finsuppLinearMap_bijective_of_moduleFinite [Module.Finite R M] :
    Function.Bijective (finsuppLinearMap S : (ι →₀ M →ₗ[R] N) → M →ₗ[R] ι →₀ N) := by
  have ⟨s, span_s⟩ := Module.finite_def.mp ‹Module.Finite R M›
  classical refine ⟨finsuppLinearMap_injective ..,
    fun x ↦ ⟨.onFinset (s.sup fun m ↦ (x m).support) (lapply · ∘ₗ x) fun i h ↦ ?_, ?_⟩⟩
  · contrapose h; exact LinearMap.ext_on span_s (by simpa using! h)
  · ext; rfl

end LinearMap
