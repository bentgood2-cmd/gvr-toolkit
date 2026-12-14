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

theorem lhs_getValueCast_of_mem [BEq α] [LawfulBEq α] {l : List ((a : α) × β a)} {x : (a : α) × β a}
    (h : x ∈ l) (distinct : DistinctKeys l) :
    getValueCast x.1 l (containsKey_of_mem h) = x.2 := by
  induction h with
  | head => simp [getValueCast, getValueCast?]
  | @tail y l hmem ih =>
    obtain (h|h) := containsKey_cons_eq_true.1
      (@containsKey_of_mem α β _ _ (y :: l) x (List.mem_of_mem_tail hmem))
    · have := containsKey_of_mem hmem ▸ containsKey_congr h ▸ distinct.containsKey_eq_false
      simp at this
    · rw [getValueCast_cons]
      split
      · rename_i hxy
        rw [distinctKeys_cons_iff] at distinct
        simp [containsKey_congr hxy, h] at distinct
      · simp [ih distinct.tail]

end Std.Internal.List
