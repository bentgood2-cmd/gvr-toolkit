import Init.Data.Vector.Count

set_option linter.listVariables true -- Enforce naming conventions for `List`/`Array`/`Vector` variables.
set_option linter.indexVariables true -- Enforce naming conventions for index variables.
namespace Vector
open Nat
section countP
variable {p q : α → Bool}

theorem lhs_size_eq_countP_add_countP {xs : Vector α n} : n = countP p xs + countP (fun a => ¬p a) xs := by
  rcases xs with ⟨xs, rfl⟩
  simp [Array.size_eq_countP_add_countP (p := p)]

end countP
end Vector
