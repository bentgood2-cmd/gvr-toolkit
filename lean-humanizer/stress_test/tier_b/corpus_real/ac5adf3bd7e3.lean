import Mathlib.Order.WithBot

variable {α β γ δ : Type*}
namespace WithBot
variable {a b : α}
open Function
end WithBot
namespace Equiv
end Equiv
section LE
variable [LE α]
end LE
section LT
variable [LT α]
end LT
namespace WithBot
variable {a b : α}
section LE
variable [LE α] [LE β] {x y : WithBot α}
end LE
section LT
variable [LT α] {x y : WithBot α}

theorem lhs_unbot_lt_iff (hx : x ≠ ⊥) : unbot x hx < b ↔ x < b := by lift x to α using hx; simp

end LT
end WithBot
