import Init.Data.Vector.Range

set_option linter.listVariables true -- Enforce naming conventions for `List`/`Array`/`Vector` variables.
set_option linter.indexVariables true -- Enforce naming conventions for index variables.
namespace Vector
open Nat

theorem lhs_not_mem_range_self {n : Nat} : n ∉ range n := by simp

end Vector
