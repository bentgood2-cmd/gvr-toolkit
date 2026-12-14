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

theorem lhs_getValue_insertList_of_contains_right [BEq α] [EquivBEq α] {l toInsert : List ((_ : α) × β)} {k : α}
    (distinct_l : DistinctKeys l)
    (distinct_toInsert: DistinctKeys toInsert)
    (contains : containsKey k toInsert) {h} :
    getValue k (insertList l toInsert) h = getValue k toInsert contains := by
  suffices some (getValue k (insertList l toInsert) h) = some (getValue k toInsert contains) from by
    injection this
  simp only [← getValue?_eq_some_getValue]
  simp only [getValue?_eq_getEntry? ]
  congr 1
  apply getEntry?_insertList_of_contains_eq_true
  . exact distinct_l
  . exact DistinctKeys_impl_Pairwise_distinct distinct_toInsert
  . exact contains

end
end Std.Internal.List
