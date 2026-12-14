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

theorem lhs_find_q_map_toProd_eq_some_iff_getKey_q_eq_some_and_getValue_q_eq_some [BEq α] [EquivBEq α]
    {β : Type v} {k k': α} {v : β} {l : List ((_ : α) × β)} :
    (l.map (fun x => (x.fst, x.snd))).find? (fun a => a.1 == k) = some (k', v) ↔
      getKey? k l = some k' ∧ getValue? k l = some v := by
  induction l with
  | nil => simp
  | cons hd tl ih =>
    simp only [List.map_cons, List.find?_cons_eq_some, Prod.mk.injEq, Bool.not_eq_eq_eq_not,
      Bool.not_true, getKey?, getValue?]
    by_cases hdfst_k: hd.fst == k
    · simp only [hdfst_k, true_and, Bool.true_eq_false, false_and, or_false, ↓reduceIte,
      Option.some.injEq]
    · simp only [hdfst_k, Bool.false_eq_true, false_and, true_and, false_or, ↓reduceIte]
      rw [ih]

end Std.Internal.List
