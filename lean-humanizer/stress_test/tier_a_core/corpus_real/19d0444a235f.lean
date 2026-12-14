import Init.Data.Vector.Lemmas

set_option linter.listVariables true -- Enforce naming conventions for `List`/`Array`/`Vector` variables.
set_option linter.indexVariables true -- Enforce naming conventions for index variables.
namespace Array
end Array
namespace Vector

theorem lhs_setIfInBounds_setIfInBounds (a : α) {b : α} {xs : Vector α n} :
    (xs.setIfInBounds i a).setIfInBounds i b = xs.setIfInBounds i b := by
  rcases xs with ⟨xs, rfl⟩
  simp

end Vector
