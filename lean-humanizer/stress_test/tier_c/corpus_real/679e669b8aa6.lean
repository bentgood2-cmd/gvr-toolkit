import Mathlib.Algebra.Module.Submodule.Pointwise

variable {α : Type*} {R : Type*} {M : Type*}
open scoped Pointwise
namespace Submodule
section Neg
section Semiring
variable [Semiring R] [AddCommGroup M] [Module R M]
variable {S : Type*} [Semiring S] [SMul S R] [Module S M] [IsScalarTower S R M]
end Semiring
end Neg
variable [Semiring R] [AddCommMonoid M] [Module R M]
section
variable [Monoid α] [DistribMulAction α M] [SMulCommClass α R M]
end
section
variable [Semiring α] [Module α M] [SMulCommClass α R M]
end
section DistribMulAction
variable {S : Type*} [Monoid S]
variable [DistribMulAction S M]
variable (s : Set S) (N : Submodule R M)
end DistribMulAction
section Group
variable {R G M : Type*} [Semiring R] [AddCommMonoid M] [Module R M]
    [Group G] [DistribMulAction G M] [SMulCommClass G R M]
    {S : Submodule R M}
open MulAction

theorem lhs_mem_stabilizer_submodule_iff_map_eq {e : G} :
    e ∈ stabilizer G S ↔ S.map (DistribSMul.toLinearMap R M e) = S := by
  rfl

end Group
end Submodule
