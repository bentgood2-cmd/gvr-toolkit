import Mathlib.Order.Filter.AtTopBot.Basic

variable {ι ι' α β : Type*}
open Set
namespace Filter
section IsDirected
variable [Preorder α] [IsDirectedOrder α] {p : α → Prop}
variable [Nonempty α]

theorem lhs_exists_eventually_atTop {r : α → β → Prop} :
    (∃ b, ∀ᶠ a in atTop, r a b) ↔ ∀ᶠ a₀ in atTop, ∃ b, ∀ a, a₀ ≤ a → r a b := by
  simp_rw [eventually_atTop, ← exists_comm (α := α)]
  exact exists_congr fun a ↦ .symm <| forall_ge_iff <| Monotone.exists fun _ _ _ hb H n hn ↦
    H n (hb.trans hn)

end IsDirected
end Filter
