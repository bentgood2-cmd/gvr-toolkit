import Init.Data.List.Count

set_option linter.listVariables true -- Enforce naming conventions for `List`/`Array`/`Vector` variables.
set_option linter.indexVariables true -- Enforce naming conventions for index variables.
namespace List
open Nat
section countP
variable {p q : α → Bool}
end countP
section count
variable [BEq α]
variable [LawfulBEq α]

theorem lhs_count_concat_self {a : α} {l : List α} : count a (concat l a) = count a l + 1 := by simp

end count
end List
