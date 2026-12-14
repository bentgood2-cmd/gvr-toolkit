import Mathlib.GroupTheory.SpecificGroups.VirtuallyCyclic

namespace Group
variable {G G' : Type*} [Group G] [Group G']

theorem IsVirtuallyCyclic.lhs_isVirtuallyNilpotent [IsVirtuallyCyclic G] :
    IsVirtuallyNilpotent G := by
  obtain ⟨H, hc, hfi⟩ := exists_isCyclic_and_finiteIndex G
  exact ⟨H, inferInstance, hfi⟩

end Group
