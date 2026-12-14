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

theorem List.lhs_getValueD_filter_containsKey_of_containsKey_right {β : Type v} [BEq α] [EquivBEq α]
    {l₁ l₂ : List ((_ : α) × β)} {k : α} {fallback : β}
    (dl₁ : DistinctKeys l₁) :
    containsKey k l₂ → getValueD k (List.filter (fun p => containsKey p.fst l₂) l₁) fallback =
      getValueD k l₁ fallback := by
  intro h
  rw [getValueD_eq_getValue?, getValueD_eq_getValue?]
  congr 1
  apply List.getValue?_filter_containsKey_of_containsKey_right dl₁ h

end FilterMap
end Std.Internal.List
