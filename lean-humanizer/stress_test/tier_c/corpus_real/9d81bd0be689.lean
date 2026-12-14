import Mathlib.LinearAlgebra.PiTensorProduct.Basic

open Function
section Semiring
variable {ι ι₂ ι₃ : Type*}
variable {R : Type*} [CommSemiring R]
variable {R₁ R₂ : Type*}
variable {s : ι → Type*} [∀ i, AddCommMonoid (s i)] [∀ i, Module R (s i)]
variable {M : Type*} [AddCommMonoid M] [Module R M]
variable {E : Type*} [AddCommMonoid E] [Module R E]
variable {F : Type*} [AddCommMonoid F]
namespace PiTensorProduct
variable (R) (s)
end PiTensorProduct
variable (R) (s)
variable {R}
open TensorProduct
namespace PiTensorProduct
section Module
variable (R) {s}
variable {R}
section DistribMulAction
variable [Monoid R₁] [DistribMulAction R₁ R] [SMulCommClass R₁ R R]
variable [Monoid R₂] [DistribMulAction R₂ R] [SMulCommClass R₂ R R]
end DistribMulAction
end Module
section Multilinear
open MultilinearMap
variable {s}
section lift
variable {φ : (Π i, s i) →ₘₗ[R] E}
end lift
section map
variable {t t' : ι → Type*}
variable [∀ i, AddCommMonoid (t i)] [∀ i, Module R (t i)]
variable [∀ i, AddCommMonoid (t' i)] [∀ i, Module R (t' i)]
variable (g : Π i, t i →ₗ[R] t' i) (f : Π i, s i →ₗ[R] t i)
attribute [local ext high] ext
variable (R s t)
variable {R s t}
end map
section
variable (R M)
end

theorem lhs_reindex_tprod (e : ι ≃ ι₂) (f : Π i, s i) :
    reindex R s e (tprod R f) = tprod R fun i ↦ f (e.symm i) := by
  dsimp [reindex]
  exact liftAux_tprod _ f

end Multilinear
end PiTensorProduct
end Semiring
