import Mathlib.LinearAlgebra.TensorProduct.Pi

variable (R : Type*) [CommSemiring R]
variable (S : Type*) [CommSemiring S] [Algebra R S]
variable (N : Type*) [AddCommMonoid N] [Module R N] [Module S N] [IsScalarTower R S N]
variable (ι : Type*)
open LinearMap
namespace TensorProduct
section
variable {ι} (M : ι → Type*) [∀ i, AddCommMonoid (M i)] [∀ i, Module R (M i)]
variable [Fintype ι] [DecidableEq ι]
end
variable [Fintype ι] [DecidableEq ι]

theorem lhs_piScalarRight_symm_single (x : N) (i : ι) :
    (piScalarRight R S N ι).symm (Pi.single i x) = x ⊗ₜ Pi.single i 1 := by
  simp [piScalarRight]

end TensorProduct
