import Mathlib.Order.UpperLower.Prod

set_option doc.verso true
set_option doc.verso.suggestions false
open Set
variable {α β : Type*}
section Preorder
variable [Preorder α] [Preorder β]
section
variable {s : Set α} {t : Set β}
end
namespace UpperSet
variable (s s₁ s₂ : UpperSet α) (t t₁ t₂ : UpperSet β) {x : α × β}
variable {s s₁ s₂ t t₁ t₂}
end UpperSet
namespace LowerSet
variable (s s₁ s₂ : LowerSet α) (t t₁ t₂ : LowerSet β) {x : α × β}
variable {s s₁ s₂ t t₁ t₂}

theorem lhs_prod_eq_bot : s ×ˢ t = ⊥ ↔ s = ⊥ ∨ t = ⊥ := by
  simp_rw [SetLike.ext'_iff]
  exact prod_eq_empty_iff

end LowerSet
end Preorder
