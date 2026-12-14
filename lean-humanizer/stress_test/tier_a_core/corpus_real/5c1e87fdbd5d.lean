import Init.Data.List.MinMaxOn

set_option doc.verso true
set_option linter.missingDocs true
set_option linter.listVariables true -- Enforce naming conventions for `List`/`Array`/`Vector` variables.
set_option linter.indexVariables true -- Enforce naming conventions for index variables.
open Std
open scoped OppositeOrderInstances
namespace List

theorem lhs_lt_apply_maxOn_iff
     [LE β] [DecidableLE β] [LT β] [IsLinearPreorder β] [LawfulOrderLT β]
    {xs : List α} {f : α → β} (h : xs ≠ []) {b : β} :
    b < f (xs.maxOn f h) ↔ ∃ x ∈ xs, b < f x := by
  letI : LE β := (inferInstance : LE β).opposite
  letI : LT β := (inferInstance : LT β).opposite
  simpa [LT.lt_opposite_iff] using! List.apply_minOn_lt_iff (f := f) h

end List
