import Mathlib.Data.Finset.Sum

open Function Multiset Sum
namespace Finset
variable {α β γ : Type*} (s : Finset α) (t : Finset β)
variable {s t} {s₁ s₂ : Finset α} {t₁ t₂ : Finset β} {a : α} {b : β} {x : α ⊕ β}
variable {u v : Finset (α ⊕ β)} {a : α} {b : β}
section
variable [DecidableEq α] [DecidableEq β]

theorem lhs_toLeft_insert_inl : (insert (inl a) u).toLeft = insert a u.toLeft := by ext y; simp

end
end Finset
