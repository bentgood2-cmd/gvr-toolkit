import Init.Data.Vector.Erase

set_option linter.listVariables true -- Enforce naming conventions for `List`/`Array`/`Vector` variables.
set_option linter.indexVariables true -- Enforce naming conventions for index variables.
namespace Vector
open Nat

theorem lhs_eraseIdx_set_eq {xs : Vector α n} {i : Nat} {a : α} {h : i < n} :
    (xs.set i a).eraseIdx i = xs.eraseIdx i := by
  rcases xs with ⟨xs⟩
  simp [Array.eraseIdx_set_eq, *]

end Vector
