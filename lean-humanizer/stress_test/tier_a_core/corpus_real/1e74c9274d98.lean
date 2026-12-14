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

theorem lhs_getValueCastD_filter_not_contains_map_fst_of_contains_map_fst_right {β : α → Type v} [BEq α] [LawfulBEq α]
    {l₁ l₂ : List ((a : α) × β a)} {k : α} {fallback : β k}
    (dl₁ : DistinctKeys l₁) :
    containsKey k l₂ → getValueCastD k (List.filter (fun p => !List.contains (l₂.map Sigma.fst) p.fst) l₁) fallback = fallback := by
  intro hyp
  rw [containsKey_eq_contains_map_fst] at hyp
  apply getValueCastD_filter_not_contains_of_contains_right
  · exact dl₁
  · exact hyp

end FilterMap
end Std.Internal.List
