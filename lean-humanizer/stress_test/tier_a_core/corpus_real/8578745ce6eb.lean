import Init.Data.Array.Find

set_option linter.listVariables true -- Enforce naming conventions for `List`/`Array`/`Vector` variables.
set_option linter.indexVariables true -- Enforce naming conventions for index variables.
namespace Array
open Nat

theorem lhs_findIdx_q_empty : (#[] : Array α).findIdx? p = none := by simp

end Array
