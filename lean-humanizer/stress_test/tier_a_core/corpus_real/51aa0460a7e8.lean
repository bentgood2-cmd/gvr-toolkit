import Init.Data.List.MinMaxOn

set_option doc.verso true
set_option linter.missingDocs true
set_option linter.listVariables true -- Enforce naming conventions for `List`/`Array`/`Vector` variables.
set_option linter.indexVariables true -- Enforce naming conventions for index variables.
open Std
open scoped OppositeOrderInstances
namespace List

theorem lhs_apply_maxOn_take_le [LE β] [DecidableLE β] [IsLinearPreorder β]
    {xs : List α} {f : α → β} {i : Nat} (h : xs.take i ≠ []) :
    f ((xs.take i).maxOn f h) ≤ f (xs.maxOn f (List.ne_nil_of_take_ne_nil h)) := by
  rw [List.maxOn_eq_minOn]
  letI : LE β := (inferInstance : LE β).opposite
  simpa [LE.le_opposite_iff] using! List.le_apply_minOn_take (f := f) h

end List
