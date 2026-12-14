import Std.Data.Internal.List.Associative

set_option linter.missingDocs true
set_option autoImplicit false
universe u v w w'
variable {α : Type u} {β : α → Type v} {γ : α → Type w}
open List (Perm Sublist pairwise_cons erase_sublist filter_sublist)
namespace Std.Internal.List
section
variable {β : Type v}
end
section
variable {β : Type v}
end
open Std.Internal.List
section
variable {β : Type v}
end
section
variable {β : Type v}
end
section
variable {β : Type v}
end
section
variable {β : Type v}
end
section
variable {β : Type v}
end
section
variable {β : Type v}
end
section
variable {β : Type v}
end
section Alter
section Dependent
variable [BEq α] [LawfulBEq α]
end Dependent
namespace Const
variable [BEq α]
variable {β : Type v}
end Const
end Alter
section Modify
namespace Const
variable {β : Type v} [BEq α]
end Const
end Modify
section FilterMap

theorem lhs_isEmpty_filter_key_iff [BEq α] [EquivBEq α] {f : α → Bool}
    {l : List ((a : α) × β a)} (hl : DistinctKeys l) :
    (l.filter fun p => f p.1).isEmpty ↔ ∀ (k : α) (h : containsKey k l), f (getKey k l h) = false := by
  simp only [List.isEmpty_iff, List.filter_eq_nil_iff, Bool.not_eq_true]
  constructor
  · intro h a ha
    specialize h (getEntry a l ha) getEntry_mem
    simp only [getKey, getKey?_eq_getEntry?, Option.get_map]
    exact h
  · intro h ⟨k, v⟩ he
    have := getEntry?_of_mem hl BEq.rfl he
    specialize h k (containsKey_eq_isSome_getEntry?.trans (Option.isSome_of_eq_some this))
    simp only [getKey, getKey?_eq_getEntry?, this] at h
    exact h

end FilterMap
end Std.Internal.List
