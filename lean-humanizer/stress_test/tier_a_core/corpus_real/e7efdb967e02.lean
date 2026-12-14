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

theorem lhs_containsKey_alterKey_self {a : α} {f : Option (β a) → Option (β a)}
    {l : List ((a : α) × β a)} (hl : DistinctKeys l) :
    containsKey a (alterKey a f l) = (f (getValueCast? a l)).isSome := by
  match l with
  | [] =>
    simp only [getValueCast?_nil, alterKey_nil]
    cases f none <;> simp
  | x :: xs =>
    simp only [alterKey]
    cases f (getValueCast? a (x :: xs))
    · simp only [hl, Option.isSome_none, containsKey_eraseKey_self]
    · simp only [containsKey_insertEntry, BEq.rfl, Bool.true_or, Option.isSome_some]

end Dependent
end Alter
end Std.Internal.List
