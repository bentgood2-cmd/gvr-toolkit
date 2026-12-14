import Std.Data.ExtDHashMap.Lemmas

set_option linter.missingDocs true
set_option autoImplicit false
attribute [local instance] Std.DHashMap.isSetoid
universe u v w w'
variable {α : Type u} {_ : BEq α} {_ : Hashable α}
variable {β : α → Type v} {γ : α → Type w}
namespace Std.ExtDHashMap
variable {m : ExtDHashMap α β}

theorem lhs_erase_eq_empty_iff [EquivBEq α] [LawfulHashable α] {k : α} :
    m.erase k = ∅ ↔ m = ∅ ∨ m.size = 1 ∧ k ∈ m := by
  cases m with | mk m
  simp only [← isEmpty_iff, ← decide_eq_decide, Bool.decide_eq_true, Bool.decide_or,
    Bool.decide_and, mem_iff_contains]
  exact DHashMap.isEmpty_erase

end Std.ExtDHashMap
