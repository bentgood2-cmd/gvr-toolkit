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

theorem lhs_containsKey_of_containsKey_filter [BEq α] [EquivBEq α]
    {f : (a : α) → β a → Bool}
    {l : List ((a : α) × β a)} {k : α} (hl : DistinctKeys l)
    (h : containsKey k (l.filter fun p => f p.1 p.2)) :
    containsKey k l := by
  rw [← List.filterMap_eq_filter] at h
  rw [containsKey_of_containsKey_filterMap' _ hl h]
  intro p
  simp only [Option.all_guard, BEq.rfl, Bool.or_true]

end FilterMap
end Std.Internal.List
