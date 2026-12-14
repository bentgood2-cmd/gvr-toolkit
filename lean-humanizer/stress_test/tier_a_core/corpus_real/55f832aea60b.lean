import Init.Data.List.Lemmas

set_option linter.listVariables true -- Enforce naming conventions for `List`/`Array`/`Vector` variables.
set_option linter.indexVariables true -- Enforce naming conventions for index variables.
namespace List
open Nat

theorem lhs_nil_eq {α} {xs : List α} : [] = xs ↔ xs = [] := by
  cases xs <;> simp

end List
