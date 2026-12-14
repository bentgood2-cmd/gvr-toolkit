import Mathlib.Topology.Algebra.Module.ClosedSubmodule

set_option doc.verso true
set_option doc.verso.suggestions false
open Function TopologicalSpace
variable {ι : Sort*} {R M N O : Type*} [Semiring R]
  [AddCommMonoid M] [TopologicalSpace M] [Module R M]
  [AddCommMonoid N] [TopologicalSpace N] [Module R N]
  [AddCommMonoid O] [TopologicalSpace O] [Module R O]
namespace ClosedSubmodule
variable {s t : ClosedSubmodule R M} {x : M}
section T1Space
variable [T1Space M]
end T1Space
end ClosedSubmodule
namespace Submodule
variable [ContinuousAdd M] [ContinuousConstSMul R M]
end Submodule
namespace ClosedSubmodule
variable [ContinuousAdd N] [ContinuousConstSMul R N] {f : M →L[R] N}
variable {s t : ClosedSubmodule R N} {x : N}
end ClosedSubmodule
namespace ClosedSubmodule
variable (f : M ≃L[R] N)
variable (s : ClosedSubmodule R M)

theorem lhs_mapEquiv_inf_eq (f : M ≃L[R] N) {s t : ClosedSubmodule R M} :
    (s ⊓ t).mapEquiv f = s.mapEquiv f ⊓ t.mapEquiv f := by
  ext x
  simp only [Submodule.carrier_eq_coe, coe_toSubmodule, SetLike.mem_coe, toSubmodule_inf,
    Submodule.coe_inf, Set.mem_inter_iff, mem_mapEquiv_iff, mem_inf]

end ClosedSubmodule
