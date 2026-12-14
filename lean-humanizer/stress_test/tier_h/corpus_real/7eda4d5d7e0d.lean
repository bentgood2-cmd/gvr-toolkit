import Mathlib.Topology.ContinuousMap.Ordered

variable {α β : Type*} [TopologicalSpace α] [TopologicalSpace β]
namespace ContinuousMap
section SemilatticeSup
variable [SemilatticeSup β] [ContinuousSup β]
end SemilatticeSup
section SemilatticeInf
variable [SemilatticeInf β] [ContinuousInf β]

theorem lhs_coe_inf_p {ι : Type*} {s : Finset ι} (H : s.Nonempty) (f : ι → C(α, β)) :
    ⇑(s.inf' H f) = s.inf' H fun i ↦ ⇑(f i) := by ext; simp [inf'_apply]

end SemilatticeInf
end ContinuousMap
