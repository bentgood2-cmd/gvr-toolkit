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

theorem lhs_length_filter_not_contains_map_fst_eq_length_left [BEq α] [EquivBEq α]
    {l₁ l₂ : List ((a : α) × β a)} (hl₁ : DistinctKeys l₁)
    (w : ∀ (a : α), containsKey a l₁ → containsKey a l₂ = false) :
    (l₁.filter fun p => !List.contains (l₂.map Sigma.fst) p.fst).length = l₁.length := by
  apply length_filter_not_contains_eq_length_left hl₁
  intro a mem
  rw [← List.containsKey_eq_contains_map_fst, w a mem]

end FilterMap
end Std.Internal.List
