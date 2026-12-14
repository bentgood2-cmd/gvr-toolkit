import Mathlib.Order.MinMax

set_option doc.verso true
set_option doc.verso.suggestions false
universe u v
variable {α : Type u} {β : Type v}
section
variable [LinearOrder α] [LinearOrder β] {f : α → β} {s : Set α} {a b c d : α}

theorem lhs_min_choice (a b : α) : min a b = a ∨ min a b = b := by cases le_total a b <;> simp [*]

end
