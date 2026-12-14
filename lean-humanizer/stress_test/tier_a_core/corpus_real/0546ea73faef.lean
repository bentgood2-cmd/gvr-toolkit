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

theorem lhs_length_right_le_length_insertList [BEq α] [EquivBEq α]
    {l toInsert : List ((a : α) × β a)}
    (distinct_l : DistinctKeys l)
    (distinct_toInsert : DistinctKeys toInsert) :
    toInsert.length ≤ (List.insertList l toInsert).length := by
  apply Nat.le_trans
  case m => exact (insertListIfNew toInsert l).length
  . apply length_left_le_length_insertListIfNew
  . apply Nat.le_of_eq
    . apply Perm.length_eq
      . exact @insertListIfNew_perm_insertList α β _ _ toInsert l distinct_toInsert distinct_l

end Std.Internal.List
