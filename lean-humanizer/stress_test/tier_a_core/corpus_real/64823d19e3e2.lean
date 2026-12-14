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

theorem lhs_getValue_of_mem [BEq α] [EquivBEq α] {l : List ((_ : α) × β)} {x : (_ : α) × β}
    (h : x ∈ l) {h'} (distinct : DistinctKeys l) :
    getValue x.1 l h' = x.2 := by
  induction h with
  | head => rw [getValue_cons_of_beq]; simp
  | @tail y l hmem ih =>
    obtain (h|h) := containsKey_cons_eq_true.1 h'
    · have := containsKey_of_mem hmem ▸ containsKey_congr h ▸ distinct.containsKey_eq_false
      simp at this
    · rw [getValue_cons_of_false, ih distinct.tail]
      refine Bool.not_eq_true _ ▸ (fun hb => ?_)
      simp [← containsKey_congr hb, distinct.containsKey_eq_false] at h

end
end Std.Internal.List
