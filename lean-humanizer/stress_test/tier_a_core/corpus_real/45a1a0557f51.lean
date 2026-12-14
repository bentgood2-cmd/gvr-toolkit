import Init.Data.List.MinMaxOn

set_option doc.verso true
set_option linter.missingDocs true
set_option linter.listVariables true -- Enforce naming conventions for `List`/`Array`/`Vector` variables.
set_option linter.indexVariables true -- Enforce naming conventions for index variables.
open Std
open scoped OppositeOrderInstances
namespace List

theorem lhs_isSome_minOn_q_iff [LE β] [DecidableLE β] {f : α → β} {xs : List α} :
    (xs.minOn? f).isSome ↔ xs ≠ [] := by
  fun_cases xs.minOn? f <;> simp

end List
