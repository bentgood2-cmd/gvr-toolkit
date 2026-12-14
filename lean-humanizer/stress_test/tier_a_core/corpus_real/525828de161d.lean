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

theorem lhs_getValue_modifyKey [EquivBEq α] {k k' : α} {f : β → β} (l : List ((_ : α) × β))
    (hl : DistinctKeys l) (h : containsKey k' (modifyKey k f l)) :
    getValue k' (modifyKey k f l) h =
      if heq : k == k' then
        haveI h' : containsKey k l := by rwa [containsKey_modifyKey, ← containsKey_congr heq] at h
         f (getValue k l h')
      else
        haveI h' : containsKey k' l := by rwa [containsKey_modifyKey] at h
        getValue k' l h' := by
  simp only [modifyKey_eq_alterKey, getValue_alterKey, hl]
  split
  next heq =>
    haveI h' : containsKey k l := by rwa [containsKey_modifyKey, ← containsKey_congr heq] at h
    simp [getValue?_eq_some_getValue, h']
  · rfl

end Const
end Modify
end Std.Internal.List
