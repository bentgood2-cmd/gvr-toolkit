import Mathlib.Topology.UnitInterval

noncomputable section
open Set Int Set.Icc
namespace unitInterval

theorem lhs_lt_symm_comm {i j : I} : i < σ j ↔ j < σ i := by
  rw [← symm_lt_symm, symm_symm]

end unitInterval
end
