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

theorem lhs_getKey_insertList_of_contains_left_of_contains_right_eq_false [BEq α] [EquivBEq α]
    {l toInsert : List ((a : α) × β a)} {k : α} {m}
    (distinct_l : DistinctKeys l)
    (distinct_toInsert : DistinctKeys toInsert) :
    (mem : containsKey k l) →
    (∃ (mem₂ : containsKey k toInsert), getKey k (insertList l toInsert) m = getKey k toInsert mem₂)
    ∨ getKey k (insertList l toInsert) m = getKey k l mem := by
  intro mem
  apply Or.elim <| Classical.em <| containsKey k toInsert = true
  case left =>
    intro toInsert_contains_k
    apply Or.inl
    refine ⟨toInsert_contains_k, ?_⟩
    apply getKey_insertList_of_contains_right
    . exact distinct_l
    . exact distinct_toInsert
  case right =>
    intro toInsert_not_contains_k
    apply Or.inr
    suffices some (getKey k (insertList l toInsert) m) = some (getKey k l mem) from by
      injection this
    simp only [← getKey?_eq_some_getKey]
    rw [@List.getKey?_insertList_of_contains_eq_false_right α β _ _ l toInsert k (by simp only [toInsert_not_contains_k])]

end Std.Internal.List
