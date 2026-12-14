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

theorem lhs_getKey_q_filter_not_contains [BEq α] [EquivBEq α]
    {l₁ : List ((a : α) × β a)} {l₂ : List α} {k : α}
    (dl₁ : DistinctKeys l₁) :
    getKey? k (List.filter (fun p => !List.contains l₂ p.fst) l₁) =
    if List.contains l₂ k = true then none else getKey? k l₁ := by
  simp only [getKey?_eq_getEntry?]
  split
  case isTrue h =>
    suffices (getEntry? k (List.filter (fun p => !List.contains l₂ p.fst) l₁)) = none by
      simp [this]
    rw [getEntry?_filter]
    · simp [Option.filter]
      split
      case h_1 _ kv heq =>
        have key_eq := beq_of_getEntry?_eq_some heq
        rw [List.contains_congr (BEq.symm key_eq)] at h
        simp [h]
      case h_2 => rfl
    · exact dl₁
  case isFalse h =>
    rw [getEntry?_filter]
    · congr 1
      simp [Option.filter]
      split
      case h_1 _ val heq =>
        rw [heq]
        have key_eq := beq_of_getEntry?_eq_some heq
        simp at h
        rw [List.contains_congr (BEq.symm key_eq)] at h
        simp [h]
      case h_2 _ heq =>
        simp only [heq]
    · exact dl₁

end FilterMap
end Std.Internal.List
