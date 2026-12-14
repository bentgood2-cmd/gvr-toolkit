import Mathlib.Data.List.Triplewise

namespace List
variable {α β : Type*}
variable {a b c : α} {l l₁ l₂ : List α} {p q : α → α → α → Prop} {f : α → β} {p' : β → β → β → Prop}
variable (a b p)
variable {a b p}

theorem lhs_triplewise_triple : [a, b, c].Triplewise p ↔ p a b c := by
  simp [triplewise_cons]

end List
