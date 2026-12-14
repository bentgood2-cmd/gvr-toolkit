import Init.Data.List.Lemmas

set_option linter.listVariables true -- Enforce naming conventions for `List`/`Array`/`Vector` variables.
set_option linter.indexVariables true -- Enforce naming conventions for index variables.
namespace List
open Nat
set_option linter.unusedVariables false in -- See https://github.com/leanprover/lean4/issues/5259

theorem lhs_contains_congr [BEq α] [PartialEquivBEq α] {l : List α} {x y : α} (h : x == y) :
    l.contains x = l.contains y := by
  simp only [contains_eq_any_beq]
  exact any_congr rfl fun a => BEq.congr_left h

end List
