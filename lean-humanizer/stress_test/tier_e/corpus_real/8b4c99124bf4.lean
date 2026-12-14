import Mathlib.Logic.Function.Basic

open Function
universe u v w x
namespace Function
section
variable {α β γ : Sort*} {f : α → β}
section onFun
variable (r : β → β → Prop) (f : α → β)
end onFun
section swap
variable (r : α → α → Prop)
end swap
end
section InvFun
variable {α β : Sort*} [Nonempty α] {f : α → β} {b : β}
end InvFun
section SurjInv
variable {α : Sort u} {β : Sort v} {γ : Sort w} {f : α → β}
end SurjInv
section Update
variable {α : Sort u} {β : α → Sort v} {α' : Sort w} [DecidableEq α]
  {f : (a : α) → β a} {a : α} {b : β a}

theorem lhs_exists_update_iff (f : ∀ a, β a) {a : α} {b : β a} (p : ∀ a, β a → Prop) :
    (∃ x, p x (update f a b x)) ↔ p a b ∨ ∃ x ≠ a, p x (f x) := by
  rw [← not_forall_not, forall_update_iff f fun a b ↦ ¬p a b]
  simp [-not_and, not_and_or]

end Update
end Function
