import Mathlib.RingTheory.Flat.Equalizer

universe t u
noncomputable section
open TensorProduct
variable {R : Type*} (S : Type*) [CommRing R] [CommRing S] [Algebra R S]
section Module
variable (M : Type*) [AddCommGroup M] [Module R M] [Module S M] [IsScalarTower R S M]
variable {N P : Type*} [AddCommGroup N] [AddCommGroup P] [Module R N] [Module R P]
  (f g : N →ₗ[R] P)

theorem LinearMap.lhs_tensorEqLocus_coe (x : M ⊗[R] (LinearMap.eqLocus f g)) :
    (tensorEqLocus S M f g x : M ⊗[R] N) = (eqLocus f g).subtype.lTensor M x := by
  induction x <;> simp_all

end Module
end
