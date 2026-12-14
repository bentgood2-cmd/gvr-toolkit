import Init.Data.Vector.Range

set_option linter.listVariables true -- Enforce naming conventions for `List`/`Array`/`Vector` variables.
set_option linter.indexVariables true -- Enforce naming conventions for index variables.
namespace Vector
open Nat

theorem lhs_zipIdx_map {f : α → β} {xs : Vector α n} {k : Nat} :
    zipIdx (xs.map f) k = (zipIdx xs k).map (Prod.map f id) := by
  rcases xs with ⟨xs, rfl⟩
  simp [Array.zipIdx_map]

end Vector
