import Init.Data.List.Lemmas

set_option linter.listVariables true -- Enforce naming conventions for `List`/`Array`/`Vector` variables.
set_option linter.indexVariables true -- Enforce naming conventions for index variables.
namespace List
open Nat
set_option linter.unusedVariables false in -- See https://github.com/leanprover/lean4/issues/5259

theorem lhs_flatMap_reverse {β} {l : List α} {f : α → List β} : l.reverse.flatMap f = (l.flatMap (reverse ∘ f)).reverse := by
  induction l <;> simp_all

end List
