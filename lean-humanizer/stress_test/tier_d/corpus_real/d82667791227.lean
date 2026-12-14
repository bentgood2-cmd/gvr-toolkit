import Mathlib.LinearAlgebra.Basis.Defs

noncomputable section
universe u
open Function Set Submodule Finsupp
variable {ι : Type*} {ι' : Type*} {R : Type*}
variable {M : Type*} {M' M'' : Type*}
namespace Module
variable [Semiring R]
variable [AddCommMonoid M] [Module R M] [AddCommMonoid M'] [Module R M']
namespace Basis
variable (b : Basis ι R M) (i : ι) (c : R) (x : M)
section repr

theorem lhs_repr_linearCombination (v) : b.repr (Finsupp.linearCombination _ b v) = v := by
  rw [← b.coe_repr_symm]
  exact b.repr.apply_symm_apply v

end repr
end Basis
end Module
end
