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

theorem lhs_getValue_q_insertList [BEq α] [EquivBEq α]
    {l toInsert : List ((_ : α) × β)} {k : α}
    (distinct_l : DistinctKeys l)
    (distinct_toInsert: DistinctKeys toInsert) :
    getValue? k (insertList l toInsert) = (getValue? k toInsert).or (getValue? k l) := by
  simp only [getValue?_eq_getEntry?]
  simp only [← Option.map_or]
  congr 1
  apply getEntry?_insertList distinct_l (DistinctKeys_impl_Pairwise_distinct distinct_toInsert)

end
end Std.Internal.List
