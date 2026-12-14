import Mathlib.Topology.Algebra.Group.Quotient

open Topology
open scoped Pointwise
variable {G : Type*} [TopologicalSpace G] [Group G]
namespace QuotientGroup
section ContinuousMul
variable [SeparatelyContinuousMul G] {N : Subgroup G}

theorem lhs_t1Space_iff :
    T1Space (G ⧸ N) ↔ IsClosed (N : Set G) := by
  rw [← QuotientGroup.preimage_mk_one, MulAction.IsPretransitive.t1Space_iff G (mk 1),
      isClosed_coinduced]
  rfl

end ContinuousMul
end QuotientGroup
