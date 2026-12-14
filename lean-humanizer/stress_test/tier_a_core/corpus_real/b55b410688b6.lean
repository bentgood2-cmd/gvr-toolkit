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

theorem lhs_getValueD_insertList_of_contains_eq_false_right [BEq α] [EquivBEq α]
    {l toInsert : List ((_ : α) × β)} {k : α} {fallback : β}
    (not_contains : containsKey k toInsert = false) :
    getValueD k (insertList l toInsert) fallback = getValueD k l fallback := by
  simp only [getValueD_eq_getValue?]
  congr 1
  exact getValue?_insertList_of_contains_eq_false_right not_contains

end
end Std.Internal.List
