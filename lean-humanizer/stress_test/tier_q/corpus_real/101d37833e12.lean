import Mathlib.Data.Prod.Basic

set_option doc.verso true
set_option doc.verso.suggestions false
variable {α : Type*} {β : Type*} {γ : Type*} {δ : Type*}
namespace Prod

theorem lhs_swap_eq_iff_eq_swap {x : α × β} {y : β × α} : x.swap = y ↔ x = y.swap := by grind

end Prod
