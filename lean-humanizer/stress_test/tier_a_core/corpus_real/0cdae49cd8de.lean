import Init.Data.Vector.Lemmas

set_option linter.listVariables true -- Enforce naming conventions for `List`/`Array`/`Vector` variables.
set_option linter.indexVariables true -- Enforce naming conventions for index variables.
namespace Array
end Array
namespace Vector

theorem lhs_getElem_q_append {xs : Vector α n} {ys : Vector α m} {i : Nat} :
    (xs ++ ys)[i]? = if i < n then xs[i]? else ys[i - n]? := by
  split <;> rename_i h
  · exact getElem?_append_left h
  · exact getElem?_append_right (by simpa using h)

end Vector
