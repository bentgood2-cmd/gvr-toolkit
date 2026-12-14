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

theorem lhs_getEntry_mem [BEq α] {l : List ((a : α) × β a)} {k : α} {h} :
    getEntry k l h ∈ l := by
  simp only [getEntry]
  have h' := containsKey_eq_isSome_getEntry?.symm.trans h
  change (getEntry? k l).get h' ∈ l
  clear h
  induction l using assoc_induction with
  | nil => contradiction
  | cons k v l ih =>
    simp only [getEntry?_cons]
    split
    · exact List.mem_cons_self
    · simp only [List.mem_cons]
      exact .inr (ih _)

end Std.Internal.List
