import Init.Data.Vector.InsertIdx

set_option linter.listVariables true -- Enforce naming conventions for `List`/`Array`/`Vector` variables.
set_option linter.indexVariables true -- Enforce naming conventions for index variables.
open Function Nat
namespace Vector
universe u
variable {α : Type u}
section InsertIdx
variable {a : α}

theorem lhs_mem_insertIdx {xs : Vector α n} {h : i ≤ n} : a ∈ xs.insertIdx i b h ↔ a = b ∨ a ∈ xs := by
  rcases xs with ⟨as, rfl⟩
  simpa using Array.mem_insertIdx

end InsertIdx
end Vector
