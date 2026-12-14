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
namespace Const
end Const
end FilterMap
section Min
namespace Const
variable {β : Type v}
end Const
namespace Const
variable {β : Type v}
end Const

theorem lhs_minKey_b_eq_head_b_keys [Ord α] [TransOrd α] [BEq α] [LawfulBEqOrd α] [Inhabited α]
    {l : List ((a : α) × β a)} (ho : l.Pairwise fun a b => compare a.1 b.1 = .lt) :
    minKey! l = (keys l).head! := by
  cases l
  · rfl
  · simp only [minKey!_eq_get!_minKey?, minKey?_eq_head?_keys ho]
    rfl

end Min
end Std.Internal.List
