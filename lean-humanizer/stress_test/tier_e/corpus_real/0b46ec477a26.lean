import Mathlib.RingTheory.TensorProduct.Finite

open Function (Surjective)
namespace Submodule
variable {R M N : Type*} [CommSemiring R] [AddCommMonoid M]
  [AddCommMonoid N] [Module R M] [Module R N] {I : Submodule R N}
open TensorProduct LinearMap
open TensorProduct LinearMap
end Submodule
section ModuleAndAlgebra
variable (R A M N : Type*)
end ModuleAndAlgebra
section NontrivialTensorProduct
variable (R M : Type*) [CommRing R] [AddCommGroup M] [Module R M] [Module.Finite R M] [Nontrivial M]

theorem Module.lhs_exists_surjective_quotient_of_finite :
    ∃ (I : Ideal R) (f : M →ₗ[R] R ⧸ I), I ≠ ⊤ ∧ Function.Surjective f := by
  obtain ⟨N, hN, ⟨x, hx⟩⟩ := Module.exists_isPrincipal_quotient_of_finite R M
  let f := (LinearMap.toSpanSingleton R _ x).quotKerEquivOfSurjective
    (by rw [← LinearMap.range_eq_top, ← LinearMap.span_singleton_eq_range, hx])
  refine ⟨_, f.symm.toLinearMap.comp N.mkQ, fun e ↦ ?_, f.symm.surjective.comp N.mkQ_surjective⟩
  obtain rfl : x = 0 := by simpa using congr($(LinearMap.ker_eq_top.mp e) 1)
  have : Nontrivial (M ⧸ N) := by rwa [Submodule.Quotient.nontrivial_iff]
  simp at hx

end NontrivialTensorProduct
