import Mathlib.GroupTheory.Perm.Cycle.Factors

open Equiv Function Finset
variable {α β : Type*}
namespace Equiv.Perm
section CycleOf
variable {f g : Perm α} {x y : α}
end CycleOf
section cycleFactors
section CycleFactorsFinset
variable [DecidableEq α] [Fintype α] (f : Perm α)

theorem lhs_cycleOf_ne_one_iff_mem_cycleFactorsFinset {g : Equiv.Perm α} {x : α} :
    g.cycleOf x ≠ 1 ↔ g.cycleOf x ∈ g.cycleFactorsFinset := by
  rw [cycleOf_mem_cycleFactorsFinset_iff, mem_support, ne_eq, cycleOf_eq_one_iff]

end CycleFactorsFinset
end cycleFactors
end Equiv.Perm
