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

theorem lhs_mem_replaceEntry_of_true [BEq α] [PartialEquivBEq α] {l : List ((a : α) × β a)}
    {k : α} {v : β k} (hl : containsKey k l = true) :
    ⟨k, v⟩ ∈ replaceEntry k v l := by
  induction l using assoc_induction
  · simp at hl
  next k' v' l ih =>
    cases h : k' == k <;> simp_all [replaceEntry_cons]

end Std.Internal.List
