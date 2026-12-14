import Mathlib.RingTheory.AdicCompletion.AsTensorProduct

universe u v
variable {R : Type*} [CommRing R] (I : Ideal R)
variable (M : Type*) [AddCommGroup M] [Module R M]
variable {N : Type*} [AddCommGroup N] [Module R N]
open TensorProduct
namespace AdicCompletion
section PiFintype
variable (ι : Type*)
section DecidableEq
variable [Fintype ι] [DecidableEq ι]
end DecidableEq
end PiFintype
section Noetherian
variable {R : Type u} [CommRing R] (I : Ideal R)
variable (M : Type u) [AddCommGroup M] [Module R M]
open CategoryTheory
section
variable {ι : Type} (f : (ι → R) →ₗ[R] M)
variable (hf : Function.Surjective f)
end
variable [IsNoetherianRing R]

theorem lhs_ofTensorProductEquivOfFiniteNoetherian_symm_of
    [Module.Finite R M] (x : M) :
    (ofTensorProductEquivOfFiniteNoetherian I M).symm ((of I M) x) = 1 ⊗ₜ x := by
  have h : (of I M) x = ofTensorProductEquivOfFiniteNoetherian I M (1 ⊗ₜ x) := by
    simp
  rw [h, LinearEquiv.symm_apply_apply]

end Noetherian
end AdicCompletion
