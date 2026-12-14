import Init.Data.List.Nat.Modify

set_option linter.listVariables true -- Enforce naming conventions for `List`/`Array`/`Vector` variables.
set_option linter.indexVariables true -- Enforce naming conventions for index variables.
namespace List

theorem lhs_modify_id (i) (l : List α) : l.modify i id = l := by
  simp [modify]

end List
