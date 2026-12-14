import Mathlib.LinearAlgebra.Dual.Basis

open Module Submodule LinearMap Function
noncomputable section
namespace Module.Basis
universe u v w uR uM uK uV uι
variable {R : Type uR} {M : Type uM} {V : Type uV} {ι : Type uι}
section CommSemiring
variable [CommSemiring R] [AddCommMonoid M] [Module R M] [DecidableEq ι]
variable (b : Basis ι R M)
section Finite
variable [Finite ι]

theorem lhs_toDual_toDual : b.dualBasis.toDual.comp b.toDual = Dual.eval R M := by
  refine b.ext fun i => b.dualBasis.ext fun j => ?_
  rw [LinearMap.comp_apply, toDual_apply_left, coe_toDual_self, ← coe_dualBasis,
    Dual.eval_apply, Basis.repr_self, Finsupp.single_apply, dualBasis_apply_self]

end Finite
end CommSemiring
end Module.Basis
end
