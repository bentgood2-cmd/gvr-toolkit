import Mathlib.Data.Set.Prod

open Function
namespace Set
section Prod
variable {α β γ δ : Type*} {s s₁ s₂ : Set α} {t t₁ t₂ : Set β} {a : α} {b : β}
section Mono
variable [Preorder α] {f : α → Set β} {g : α → Set γ}
end Mono
end Prod
section Diagonal
variable {α : Type*} {s t : Set α}
end Diagonal
end Set
section Pullback
open Set
variable {X Y Z}
open Function.PullbackSelf Function.Pullback
end Pullback
namespace Set
section OffDiag
variable {α : Type*} {s t : Set α} {a : α}
variable (s t)
variable {s t}
end OffDiag
section Pi
variable {ι : Type*} {α β : ι → Type*} {s s₁ s₂ : Set ι} {t t₁ t₂ : ∀ i, Set (α i)} {i : ι}
section Nonempty
variable [∀ i, Nonempty (α i)]
end Nonempty
end Pi
end Set
namespace Equiv
open Set
variable {ι ι' : Type*} {α : ι → Type*}
end Equiv
namespace Set
variable {α β γ δ : Type*} {s : Set α} {f : α → β}
section graphOn
variable {x : α × β}

theorem lhs_image_snd_graphOn (f : α → β) : Prod.snd '' s.graphOn f = f '' s := by ext x; simp

end graphOn
end Set
