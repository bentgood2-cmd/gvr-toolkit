import Mathlib.GroupTheory.SpecificGroups.Alternating.Centralizer

open Equiv Finset Function MulAction
variable {α : Type*} [Fintype α] [DecidableEq α] {g : Perm α}
namespace Equiv.Perm.OnCycleFactors
end Equiv.Perm.OnCycleFactors
namespace AlternatingGroup
open Nat Equiv.Perm.OnCycleFactors Equiv.Perm
end AlternatingGroup
namespace Equiv.Perm
open Basis OnCycleFactors
namespace IsThreeCycle
variable (h5 : 5 ≤ Nat.card α) {g : alternatingGroup α} (hg : IsThreeCycle (g : Perm α))
end IsThreeCycle
end Equiv.Perm
section Perfect
open Subgroup Equiv.Perm

theorem alternatingGroup.lhs_commutator_perm_eq (h5 : 5 ≤ Nat.card α) :
    commutator (Perm α) = alternatingGroup α := by
  apply le_antisymm alternatingGroup.commutator_perm_le
  rw [← commutator_alternatingGroup_eq_self h5]
  exact commutator_mono le_top le_top

end Perfect
