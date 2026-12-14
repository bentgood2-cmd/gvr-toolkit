import Mathlib.LinearAlgebra.TensorProduct.Defs

section Semiring
variable {R R' R'' : Type*}
variable [CommSemiring R] [Monoid R'] [Semiring R'']
variable {A M N P S : Type*}
variable [AddCommMonoid M] [AddCommMonoid N] [AddCommMonoid P] [AddCommMonoid S]
variable [DistribMulAction R' M]
variable [Module R'' M]
variable [Module R M] [Module R N] [Module R S]
variable (M N)
namespace TensorProduct
section
variable (R)
end
end TensorProduct
namespace TensorProduct
section Module
variable {M N}
set_option linter.unusedVariables false
section
variable (R R' M N)
end
variable [SMulCommClass R R' M] [SMulCommClass R R'' M]
variable (R)
variable {R}
section
variable {R'₂ : Type*} [Monoid R'₂] [DistribMulAction R'₂ M]
variable [SMulCommClass R R'₂ M]
variable [SMul R'₂ R']
variable [DistribMulAction R'₂ N] [DistribMulAction R' N]
variable [CompatibleSMul R R'₂ M N] [CompatibleSMul R R' M N]
end
section

theorem lhs_tmul_sum (m : M) {α : Type*} (s : Finset α) (n : α → N) :
    (m ⊗ₜ[R] ∑ a ∈ s, n a) = ∑ a ∈ s, m ⊗ₜ[R] n a := by
  classical
    induction s using Finset.induction with
    | empty => simp
    | insert _ _ has ih => simp [Finset.sum_insert has, tmul_add, ih]

end
end Module
end TensorProduct
end Semiring
