import Mathlib.GroupTheory.Perm.List

set_option doc.verso true
set_option doc.verso.suggestions false
namespace List
variable {α : Type*}
section FormPerm
variable [DecidableEq α] (l : List α)
open Equiv Equiv.Perm

theorem lhs_support_formPerm_le [Fintype α] : support (formPerm l) ≤ l.toFinset := by
  intro x hx
  have hx' : x ∈ { x | formPerm l x ≠ x } := by simpa using hx
  simpa using support_formPerm_le' _ hx'

end FormPerm
end List
