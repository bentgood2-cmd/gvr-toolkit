import Mathlib.Data.Set.Function

variable {α β γ δ : Type*} {ι : Sort*}
open Equiv Equiv.Perm Function
namespace Set
section equality
variable {s s₁ s₂ : Set α} {f₁ f₂ f₃ : α → β} {g : β → γ} {a : α}
end equality
variable {s s₁ s₂ : Set α} {t t₁ t₂ : Set β} {p : Set γ} {f f₁ f₂ : α → β} {g g₁ g₂ : β → γ}
  {f' f₁' f₂' : β → α} {g' : γ → β} {a : α} {b : β}
section MapsTo
end MapsTo
section injOn
end injOn
section graphOn
variable {x : α × β}
end graphOn
section surjOn
end surjOn
section bijOn
end bijOn
namespace LeftInvOn
end LeftInvOn
section RightInvOn
namespace RightInvOn
end RightInvOn
end RightInvOn
namespace InvOn
end InvOn
end Set
namespace Function
variable {s : Set α} {f : α → β} {a : α} {b : β}
variable [Nonempty α]
end Function
open Function
namespace Set
variable {s s₁ s₂ : Set α} {t : Set β} {f : α → β}
variable (f s)
variable {f s}
end Set
namespace Function
open Set
variable {fa : α → α} {fb : β → β} {f : α → β} {g : β → γ} {s t : Set α}
namespace Semiconj

theorem lhs_injOn_image (h : Semiconj f fa fb) (ha : InjOn fa s) (hf : InjOn f (fa '' s)) :
    InjOn fb (f '' s) := by
  rintro _ ⟨x, hx, rfl⟩ _ ⟨y, hy, rfl⟩ H
  simp only [← h.eq] at H
  exact congr_arg f (ha hx hy <| hf (mem_image_of_mem fa hx) (mem_image_of_mem fa hy) H)

end Semiconj
end Function
