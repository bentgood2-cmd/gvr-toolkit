import Mathlib.GroupTheory.FreeGroup.Basic

open Relation
open scoped List
universe u v w
variable {α : Type u}
attribute [local simp] List.append_eq_has_append
namespace FreeGroup
variable {L L₁ L₂ L₃ L₄ : List (α × Bool)}
namespace Red
open List -- for <+ notation
end Red
section IsReduced
open List
end IsReduced
end FreeGroup
namespace FreeGroup
variable {L L₁ L₂ L₃ : List (α × Bool)}
section lift
variable {β : Type v} [Group β] (f : α → β) {x : FreeGroup α}
variable {f}

theorem lhs_range_lift_eq_closure : (lift f).range = Subgroup.closure (Set.range f) := by
  apply le_antisymm (range_lift_le Subgroup.subset_closure)
  rw [Subgroup.closure_le]
  rintro _ ⟨a, rfl⟩
  exact ⟨FreeGroup.of a, by simp only [lift_apply_of]⟩

end lift
end FreeGroup
