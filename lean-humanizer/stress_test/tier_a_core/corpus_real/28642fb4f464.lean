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

theorem lhs_head_q_keys [Ord α] [TransOrd α]
    [LawfulEqOrd α] [LE α] [LawfulOrderOrd α] [Min α]
    [LawfulOrderLeftLeaningMin α] (l : List ((a : α) × β a)) (hs : l.Pairwise fun a b => compare a.1 b.1 = .lt) :
    (List.keys l).head? = minKey? l := by
  have sorted : List.Pairwise (fun a b => min a b = a) (keys l) := by
    apply List.Pairwise.imp (R := fun a b => compare a b = .lt)
    case H =>
      intro a b hyp
      apply LawfulOrderLeftLeaningMin.min_eq_left a b <| (LawfulOrderOrd.isLE_compare _ _).1 ?_
      simp [hyp]
    case a =>
      rw [List.keys_eq_map]
      apply List.Pairwise.map _ _ hs
      simp
  rw [← List.min?_eq_head? sorted, min?_keys]

end Min
end Std.Internal.List
